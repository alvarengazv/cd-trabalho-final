"""CLI de status e verificação estrutural; a extração usa scripts específicos."""

import argparse
import json
from pathlib import Path

import yaml

REQUIRED_PATHS = (
    "configs/pipeline.yml",
    "configs/crime_taxonomy.yml",
    "configs/sources.yml",
    "data/raw",
    "data/interim",
    "data/processed",
    "docs/data_dictionary.md",
    "docs/strava_ssp_protocol.md",
    "notebooks/01_data_quality.ipynb",
    "notebooks/06_clustering.ipynb",
)


def check_scaffold(root: Path) -> list[str]:
    """Verifica estrutura e bloqueios metodológicos; não certifica os dados."""
    errors = [f"Ausente: {p}" for p in REQUIRED_PATHS if not (root / p).exists()]
    if errors:
        return errors
    try:
        config = yaml.safe_load((root / "configs/pipeline.yml").read_text(encoding="utf-8"))
        taxonomy = yaml.safe_load((root / "configs/crime_taxonomy.yml").read_text(encoding="utf-8"))
        if config["execution_enabled"] or config["analysis"]["enabled"]:
            errors.append("O pipeline analítico deve permanecer desabilitado nesta extração.")
        if config["analysis"]["spatial_join_enabled"]:
            errors.append("O cruzamento espacial requer auditoria e protocolo ainda pendentes.")
        if taxonomy["execution_enabled"] or config["crime"]["apply_legacy_taxonomy"]:
            errors.append("A taxonomia histórica não deve filtrar as categorias brutas extraídas.")
        if config["coverage"]["missing_is_zero"]:
            errors.append("Ausência não pode ser convertida automaticamente em zero.")
        if config["study"]["crs"] != "EPSG:31983":
            errors.append("CRS métrico do protocolo divergente.")
        if config["study"]["unit"] != "segment_snapshot":
            errors.append("A unidade ativa deve ser segmento por snapshot.")
        if config["prediction"]["enabled"]:
            errors.append("Previsão histórica não é sustentada pelos contadores all-time.")
        if config["strava"]["counters_allowed_as_historical_exposure"]:
            errors.append("Contadores all-time não representam exposição histórica mensal.")
        if config["prediction"]["allow_all_time_snapshot_features_for_historical_forecast"]:
            errors.append("O snapshot all-time não pode entrar em previsões históricas.")
    except (OSError, KeyError, TypeError, yaml.YAMLError) as exc:
        errors.append(f"Configuração inválida: {exc}")
    return errors


def project_status(root: Path) -> dict:
    """Relata os arquivos efetivos sem inferir coleta, completude ou validação."""
    config_path = root / "configs/pipeline.yml"
    configuration_error = None
    try:
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        if not isinstance(config, dict):
            raise ValueError("a configuração precisa ser um mapeamento YAML")
    except (OSError, ValueError, yaml.YAMLError) as exc:
        config = {}
        configuration_error = str(exc)

    inventory = {}
    for layer in ("raw", "interim", "processed"):
        directory = root / "data" / layer
        files = sorted(
            (path for path in directory.rglob("*") if path.is_file() and path.name != ".gitkeep"),
            key=lambda path: path.as_posix(),
        )
        inventory[layer] = {
            "exists": directory.is_dir(),
            "file_count": len(files),
            "bytes": sum(path.stat().st_size for path in files),
            "files": [path.relative_to(root).as_posix() for path in files],
        }
    return {
        "stage": config.get("stage", "unknown"),
        "configuration_error": configuration_error,
        "analysis_configuration": config.get("analysis"),
        "prediction_configuration": config.get("prediction"),
        "data_inventory": inventory,
        "data_files_present": any(layer["file_count"] for layer in inventory.values()),
        "inventory_scope": "file_presence_only_not_validated_coverage_or_collection_success",
        "extraction_scripts": [
            script
            for script in ("scripts/export_ssp_json.py", "scripts/collect_strava.py")
            if (root / script).is_file()
        ],
    }


def main() -> int:
    """Executa comandos informativos com código de saída verificável."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("status", "check"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    if args.command == "status":
        result = project_status(args.root)
        print(json.dumps(result, ensure_ascii=False))
        return 1 if result["configuration_error"] else 0
    errors = check_scaffold(args.root)
    result = {"scope": "structure_and_protocol_only", "errors": errors}
    print(json.dumps(result, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())