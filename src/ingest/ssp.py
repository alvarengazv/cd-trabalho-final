"""Extração local auditável das planilhas SPDados; uma linha não implica BO único."""

from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
import unicodedata
from collections import Counter
from datetime import date, datetime, time, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterator
from zipfile import ZipFile

from openpyxl.styles.numbers import BUILTIN_FORMATS, is_date_format
from openpyxl.utils.datetime import CALENDAR_MAC_1904, CALENDAR_WINDOWS_1900, from_excel

from src.contracts import deferred

try:
    from lxml import etree as ET
except ImportError:  # pragma: no cover
    import xml.etree.ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
SCHEMA_VERSION = "ssp_local_v1"


def ingest_ssp(source_urls: list[str], raw_dir: Path) -> list[Path]:
    """Contrato remoto anterior; a importação de arquivos locais é independente."""
    deferred("ingest/ssp")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalized_text(value: Any) -> str:
    value = "" if value is None else str(value)
    value = "".join(c for c in unicodedata.normalize("NFKD", value) if not unicodedata.combining(c))
    return " ".join(value.upper().split())


def is_sao_paulo_capital(value: Any) -> bool:
    """Aliases textuais verificados da capital; não usa município de registro."""
    return normalized_text(value) in {"SAO PAULO", "S.PAULO", "S. PAULO"}


def missing_to_none(value: Any) -> Any:
    if value is None or (isinstance(value, str) and normalized_text(value) in {"", "NULL", "NULO"}):
        return None
    return value


def serializable(value: Any) -> Any:
    value = missing_to_none(value)
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    return value


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def _clear(element: Any) -> None:
    element.clear()
    if hasattr(element, "getprevious"):
        while element.getprevious() is not None:
            del element.getparent()[0]


def _iter_tag(stream: Any, tag: str) -> Iterator[Any]:
    if hasattr(ET, "LXML_VERSION"):
        yield from ET.iterparse(stream, events=("end",), tag=tag)
    else:  # pragma: no cover
        context = ET.iterparse(stream, events=("start", "end"))
        _, root = next(context)
        for event, element in context:
            if event == "end" and element.tag == tag:
                yield event, element
                root.clear()


class WorkbookStream:
    """OOXML em fluxo; fórmulas rejeitadas ou caches explicitamente auditados."""

    def __init__(self, path: Path, preserve_formula_cache: bool = False):
        self.preserve_formula_cache = preserve_formula_cache
        self.current_formulas: dict[str, dict] = {}
        self.archive = ZipFile(path)
        self.strings: list[str] = []
        if "xl/sharedStrings.xml" in self.archive.namelist():
            with self.archive.open("xl/sharedStrings.xml") as stream:
                for _, element in _iter_tag(stream, NS + "si"):
                    self.strings.append("".join(t.text or "" for t in element.iter(NS + "t")))
                    _clear(element)
        workbook = ET.fromstring(self.archive.read("xl/workbook.xml"))
        props = workbook.find(NS + "workbookPr")
        self.epoch = (
            CALENDAR_MAC_1904
            if props is not None and props.get("date1904") in {"1", "true"}
            else CALENDAR_WINDOWS_1900
        )
        relations = ET.fromstring(self.archive.read("xl/_rels/workbook.xml.rels"))
        targets = {r.get("Id"): r.get("Target") for r in relations}
        self.sheets: list[tuple[str, str]] = []
        for sheet in workbook.find(NS + "sheets"):
            target = targets[sheet.get(REL_NS + "id")]
            xml_path = (
                target.lstrip("/") if target.startswith("/") else str(PurePosixPath("xl") / target)
            )
            self.sheets.append((sheet.get("name"), xml_path))
        self.date_styles: set[int] = set()
        if "xl/styles.xml" in self.archive.namelist():
            styles = ET.fromstring(self.archive.read("xl/styles.xml"))
            custom = styles.find(NS + "numFmts")
            formats = dict(BUILTIN_FORMATS)
            if custom is not None:
                formats.update({int(f.get("numFmtId")): f.get("formatCode") for f in custom})
            xfs = styles.find(NS + "cellXfs")
            if xfs is not None:
                self.date_styles = {
                    i
                    for i, xf in enumerate(xfs)
                    if is_date_format(formats.get(int(xf.get("numFmtId", "0")), ""))
                }

    def close(self) -> None:
        self.archive.close()

    def _cell_value(self, cell: Any) -> Any:
        formula = cell.find(NS + "f")
        if formula is not None:
            if not self.preserve_formula_cache:
                raise ValueError(f"Fórmula não permitida: {cell.get('r')}")
            cached = cell.find(NS + "v")
            self.current_formulas[re.sub(r"[0-9]", "", cell.get("r"))] = {
                "cell": cell.get("r"),
                "formula": formula.text,
                "attributes": dict(formula.attrib),
                "cached_value_present": cached is not None and cached.text is not None,
                "cache_status": "source_saved_value_not_recalculated_or_verified",
            }
        kind, value = cell.get("t"), cell.find(NS + "v")
        if kind == "inlineStr":
            return "".join(t.text or "" for t in cell.iter(NS + "t"))
        if value is None or value.text is None:
            return None
        text = value.text
        if kind == "s":
            return self.strings[int(text)]
        if kind in {"str", "e", "d"}:
            return text
        if kind == "b":
            return text == "1"
        numeric = float(text)
        if int(cell.get("s", "0")) in self.date_styles:
            return from_excel(numeric, self.epoch)
        return int(numeric) if numeric.is_integer() else numeric

    def rows(self, xml_path: str) -> Iterator[tuple[int, dict[str, Any]]]:
        with self.archive.open(xml_path) as stream:
            for _, row in _iter_tag(stream, NS + "row"):
                self.current_formulas = {}
                values = {
                    re.sub(r"[0-9]", "", cell.get("r")): self._cell_value(cell)
                    for cell in row
                    if cell.tag == NS + "c"
                }
                yield int(row.get("r")), values
                _clear(row)


def parse_date(value: Any) -> tuple[str | None, str]:
    value = missing_to_none(value)
    if value is None:
        return None, "ausente"
    if isinstance(value, datetime):
        return value.date().isoformat(), "valida"
    if isinstance(value, date):
        return value.isoformat(), "valida"
    if isinstance(value, str):
        stripped = value.strip()
        for fmt in (
            "%d/%m/%Y",
            "%d/%m/%Y %H:%M:%S",
            "%Y-%m-%d",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%d %H:%M:%S",
        ):
            try:
                return datetime.strptime(stripped, fmt).date().isoformat(), "valida"
            except ValueError:
                pass
    return None, "nao_interpretavel"


def parse_coordinate(value: Any) -> float | None:
    value = missing_to_none(value)
    if value is None or isinstance(value, bool):
        return None
    try:
        parsed = float(str(value).strip().replace(",", "."))
        return parsed if math.isfinite(parsed) else None
    except (TypeError, ValueError):
        return None


def coordinate_status(lat_raw: Any, lon_raw: Any) -> tuple[float | None, float | None, str]:
    lat, lon = parse_coordinate(lat_raw), parse_coordinate(lon_raw)
    if missing_to_none(lat_raw) is None or missing_to_none(lon_raw) is None:
        status = "ausente_ou_incompleta"
    elif lat is None or lon is None:
        status = "nao_numerica"
    elif lat == 0 or lon == 0:
        status = "zero"
    elif not (-90 <= lat <= 90 and -180 <= lon <= 180):
        status = "fora_limites_globais"
    elif not (-24.1 <= lat <= -23.3 and -46.9 <= lon <= -46.3):
        status = "fora_envelope_aproximado_capital"
    else:
        status = "plausivel_envelope_capital"
    return lat, lon, status


def find_field(headers: list[str], prefix: str) -> str | None:
    return next((header for header in headers if header.startswith(prefix)), None)


def normalize_record(row: dict[str, Any], sheet: str, line: int, year: int) -> dict[str, Any]:
    municipality_field = find_field(list(row), "NOME_MUNICIPIO_CIRCUN")
    occurrence_raw = row.get("DATA_OCORRENCIA_BO")
    register_raw = row.get("DATA_REGISTRO", row.get("DATA_COMUNICACAO_BO"))
    occurrence, occurrence_status = parse_date(occurrence_raw)
    register, register_status = parse_date(register_raw)
    lat_raw, lon_raw = row.get("LATITUDE"), row.get("LONGITUDE")
    lat, lon, coordinates = coordinate_status(lat_raw, lon_raw)
    key_fields = [missing_to_none(row.get(key)) for key in ("NOME_DELEGACIA", "NUM_BO", "ANO_BO")]
    key = (
        hashlib.sha256(_json(key_fields).encode()).hexdigest()
        if all(v is not None for v in key_fields)
        else None
    )
    ibge = serializable(row.get("CD_IBGE"))
    ibge_text = str(ibge).removesuffix(".0") if ibge is not None else None
    return {
        "id_linha": f"{year}:{sheet}:{line}",
        "aba": sheet,
        "linha": line,
        "chave_bo_candidata_sha256": key,
        "municipio_ocorrencia": serializable(row.get(municipality_field)),
        "municipio_registro": serializable(row.get("NOME_MUNICIPIO", row.get("CIDADE"))),
        "codigo_ibge": ibge,
        "localidade": {
            "logradouro": serializable(row.get("LOGRADOURO")),
            "numero": serializable(row.get("NUMERO_LOGRADOURO")),
            "bairro": serializable(row.get("BAIRRO")),
            "latitude": lat,
            "longitude": lon,
            "latitude_original": serializable(lat_raw),
            "longitude_original": serializable(lon_raw),
        },
        "tipo_crime": {
            "rubrica": serializable(row.get("RUBRICA")),
            "natureza_apurada": serializable(row.get("NATUREZA_APURADA")),
        },
        "data_ocorrencia": occurrence,
        "data_registro": register,
        "data_ocorrencia_original": serializable(occurrence_raw),
        "data_registro_original": serializable(register_raw),
        "hora_ocorrencia": serializable(row.get("HORA_OCORRENCIA_BO")),
        "periodo_ocorrencia": serializable(row.get("DESC_PERIODO", row.get("DESCR_PERIODO"))),
        "local": {
            "tipo": serializable(row.get("DESCR_TIPOLOCAL")),
            "subtipo": serializable(row.get("DESCR_SUBTIPOLOCAL")),
        },
        "descr_conduta": serializable(row.get("DESCR_CONDUTA")),
        "mes_estatistica": serializable(row.get("MES_ESTATISTICA")),
        "ano_estatistica": serializable(row.get("ANO_ESTATISTICA")),
        "qualidade": {
            "coordenadas": coordinates,
            "data_ocorrencia": occurrence_status,
            "data_registro": register_status,
            "fato_fora_ano_arquivo": occurrence[:4] != str(year) if occurrence else None,
            "registro_anterior_fato": register < occurrence if register and occurrence else None,
            "codigo_ibge_divergente": ibge_text not in {"355030", "3550308"} if ibge_text else None,
        },
    }


def export_ssp_workbook(
    source: Path,
    output_dir: Path,
    report_dir: Path,
    raw_dir: Path | None = None,
    progress: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Recorte por município do fato. Preserva raw, datas e coordenadas anômalas.

    JSON comum com metadados e array registros, gravado em fluxo. Sem geocodificação,
    imputação, taxonomia derivada ou deduplicação automática.
    """
    source = source.resolve()
    match = re.search(r"(20\d{2})", source.stem)
    if not match:
        raise ValueError("Nome da planilha deve conter o ano de referência")
    year = int(match.group(1))
    original_hash = sha256_file(source)
    provenance = {
        "arquivo": source.name,
        "caminho_local_encontrado": str(source),
        "origem_declarada": "SSP-SP Dados sem mistério; arquivo local fornecido pelo usuário",
        "url_download": None,
        "download_em": None,
        "licenca": "não verificada no arquivo fornecido",
        "acesso_local_em_utc": datetime.now(timezone.utc).isoformat(),
        "sha256": original_hash,
        "tamanho_bytes": source.stat().st_size,
        "ano_nominal_arquivo": year,
        "raw_preexistente": True,
    }
    if raw_dir is not None:
        raw_dir.mkdir(parents=True, exist_ok=True)
        target = (raw_dir / source.name).resolve()
        if target != source:
            if target.exists() and sha256_file(target) != original_hash:
                raise FileExistsError("Original raw existente difere da entrada; nada sobrescrito")
            if not target.exists():
                shutil.copy2(source, target)
                provenance["raw_preexistente"] = False
            if sha256_file(target) != original_hash:
                raise ValueError("Hash da cópia raw não coincide com entrada")
            source = target
    provenance["caminho_raw"] = str(source)
    output_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / f"ssp_capital_{year}.json"
    partial = output.with_suffix(".json.partial")
    stats: Counter[str] = Counter()
    groups: Counter[tuple[str, str, str, str, str]] = Counter()
    quality: Counter[str] = Counter()
    candidate_keys: Counter[str] = Counter()
    fingerprints: set[bytes] = set()
    exact_duplicates = 0
    dates: dict[str, list[str | None]] = {"fato": [None, None], "registro": [None, None]}
    sheet_reports: list[dict[str, Any]] = []
    workbook = WorkbookStream(source, preserve_formula_cache=True)
    try:
        with partial.open("w", encoding="utf-8", newline="\n") as stream:
            metadata = {
                "schema_version": SCHEMA_VERSION,
                "fonte": provenance,
                "unidade": "linha_original_sem_deduplicacao",
                "politica_formulas": "valor_cache_da_fonte_sem_recalculo; formula preservada",
                "recorte": "municipio da circunscricao do fato em SAO PAULO, S.PAULO ou S. PAULO",
            }
            stream.write(_json(metadata)[:-1] + ',"registros":[\n')
            first = True
            for sheet, xml_path in workbook.sheets:
                rows = iter(workbook.rows(xml_path))
                first_row = next(rows, None)
                if first_row is None:
                    continue
                _, header_cells = first_row
                headers = {
                    col: str(value).strip()
                    for col, value in header_cells.items()
                    if value is not None
                }
                if "DATA_OCORRENCIA_BO" not in headers.values():
                    sheet_reports.append({"aba": sheet, "tipo": "dicionario_ou_nao_tabular"})
                    continue
                city_field = find_field(list(headers.values()), "NOME_MUNICIPIO_CIRCUN")
                if city_field is None:
                    raise ValueError(f"{sheet}: município do fato ausente; não usar registro")
                if len(set(headers.values())) != len(headers):
                    raise ValueError(f"{sheet}: cabeçalho com colunas duplicadas")
                sheet_stats: Counter[str] = Counter()
                for line, cells in rows:
                    row = {
                        header: missing_to_none(cells.get(col)) for col, header in headers.items()
                    }
                    if all(v is None for v in row.values()):
                        stats["linhas_vazias"] += 1
                        sheet_stats["linhas_vazias"] += 1
                        continue
                    stats["linhas_fonte"] += 1
                    formulas = {
                        headers.get(col, col): value
                        for col, value in workbook.current_formulas.items()
                    }
                    if formulas:
                        stats["linhas_com_formula_cache_nao_verificado"] += 1
                        stats["celulas_com_formula"] += len(formulas)
                    sheet_stats["linhas_fonte"] += 1
                    city = normalized_text(row.get(city_field))
                    selection = (
                        "capital"
                        if is_sao_paulo_capital(city)
                        else ("municipio_ausente" if not city else "outro_municipio")
                    )
                    stats[selection] += 1
                    sheet_stats[selection] += 1
                    day, _ = parse_date(row.get("DATA_OCORRENCIA_BO"))
                    month = day[:7] if day else "data_ausente_ou_invalida"
                    rubric = str(row.get("RUBRICA") or "rubrica_ausente")
                    nature = str(row.get("NATUREZA_APURADA") or "natureza_ausente")
                    coord = coordinate_status(row.get("LATITUDE"), row.get("LONGITUDE"))[2]
                    groups[(month, rubric, nature, selection, coord)] += 1
                    if selection == "capital":
                        record = normalize_record(row, sheet, line, year)
                        record["formulas_originais"] = formulas
                        record["qualidade"]["formula_cache_nao_verificado"] = bool(formulas)
                        fingerprint = hashlib.sha256(
                            _json({k: serializable(v) for k, v in row.items()}).encode()
                        ).digest()
                        if fingerprint in fingerprints:
                            exact_duplicates += 1
                        fingerprints.add(fingerprint)
                        key = record["chave_bo_candidata_sha256"]
                        if key:
                            candidate_keys[key] += 1
                        else:
                            quality["chave_bo_candidata_ausente"] += 1
                        for name, value in record["qualidade"].items():
                            quality[f"{name}:{value}"] += 1
                        for group in ("localidade", "tipo_crime", "local"):
                            for name, value in record[group].items():
                                if value is None:
                                    quality[f"ausente:{group}.{name}"] += 1
                        for name in ("descr_conduta", "hora_ocorrencia", "periodo_ocorrencia"):
                            if record[name] is None:
                                quality[f"ausente:{name}"] += 1
                        for name, value in (
                            ("fato", record["data_ocorrencia"]),
                            ("registro", record["data_registro"]),
                        ):
                            if value:
                                limits = dates[name]
                                limits[0] = min(value, limits[0]) if limits[0] else value
                                limits[1] = max(value, limits[1]) if limits[1] else value
                        stream.write(("" if first else ",\n") + _json(record))
                        first = False
                    if progress and stats["linhas_fonte"] % 100_000 == 0:
                        progress(
                            f"{year}: {stats['linhas_fonte']:,} linhas lidas; "
                            f"{stats['capital']:,} da capital"
                        )
                sheet_reports.append(
                    {
                        "aba": sheet,
                        "tipo": "dados",
                        "colunas_originais": list(headers.values()),
                        "campo_recorte": city_field,
                        "contagens": dict(sheet_stats),
                    }
                )
            stream.write("\n]}\n")
    finally:
        workbook.close()
    if sha256_file(source) != original_hash:
        raise ValueError("Original alterado durante leitura; resultado permanece parcial")
    partial.replace(output)
    report = {
        "schema_version": SCHEMA_VERSION,
        "fonte": provenance,
        "concluido_em_utc": datetime.now(timezone.utc).isoformat(),
        "saida": {
            "arquivo": str(output),
            "sha256": sha256_file(output),
            "tamanho_bytes": output.stat().st_size,
        },
        "contagens": dict(stats),
        "abas": sheet_reports,
        "qualidade_capital": dict(sorted(quality.items())),
        "intervalos_datas_capital": dates,
        "duplicatas_capital": {
            "linhas_exatas_repetidas_em_todas_colunas": exact_duplicates,
            "linhas_distintas_em_todas_colunas": len(fingerprints),
            "chaves_bo_candidatas_distintas": len(candidate_keys),
            "chaves_bo_candidatas_com_multiplas_linhas": sum(
                n > 1 for n in candidate_keys.values()
            ),
            "linhas_excedentes_por_chave_candidata": sum(n - 1 for n in candidate_keys.values()),
            "politica": "todas preservadas; chave candidata não valida unidade BO",
        },
        "contagens_por_mes_fato_categoria_recorte": [
            {
                "mes_fato": k[0],
                "rubrica": k[1],
                "natureza_apurada": k[2],
                "recorte": k[3],
                "coordenadas": k[4],
                "linhas": n,
            }
            for k, n in sorted(groups.items())
        ],
        "limitacoes": [
            "Origem remota, data de download e licença não verificadas.",
            "Fórmulas não executadas; valores cache da fonte preservados e sinalizados.",
            "Ano nominal/estatístico não garante que o fato ocorreu naquele ano.",
            "Recorte usa município da circunscrição do fato; limite geométrico não aplicado.",
            "Envelope é triagem de plausibilidade, não pertença municipal ou CRS confirmado.",
            "Ausências e valores originais preservados; sem geocodificação ou imputação.",
            "Contagens de linhas não são estatísticas oficiais nem crimes únicos.",
            "Duplicação exata auditada dentro do ano; cruzamento entre anos ainda pendente.",
            "Não há confirmação de cobertura integral de naturezas, meses ou localidades.",
        ],
    }
    report_path = report_dir / f"ssp_extraction_{year}.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    manifest = {k: v for k, v in report.items() if k != "contagens_por_mes_fato_categoria_recorte"}
    (output_dir / f"ssp_capital_{year}.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if progress:
        progress(f"{year}: concluído, {stats['capital']:,} linhas exportadas")
    return report
