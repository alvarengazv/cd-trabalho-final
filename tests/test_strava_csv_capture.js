const test = require("node:test");
const assert = require("node:assert/strict");
const core = require("../src/scraper/coletar_detalhes_chrome.js");

function sample() {
  return {id: 123, metadata: {name: "Praça", displayLocation: "São Paulo", activityType: "Run"},
    location: [[-23.5, -46.6], [-23.51, -46.61]], totalAthletes: 0,
    totalEfforts: 0, measurements: {distance: 1234.5}};
}

test("CSV com BOM, vírgula, aspas e CRLF", () => {
  const rows = core.parseCsv('\uFEFFid,nome,esporte\r\n123,"A ""Praça"", B",Run\r\n124,Bike,Ride\r\n');
  assert.deepEqual(rows, [
    {id: "123", nome: 'A "Praça", B', esporte: "Run"},
    {id: "124", nome: "Bike", esporte: "Ride"}
  ]);
  assert.equal(core.selectRows(rows).rows.length, 1);
  assert.equal(core.selectRows(rows, true).rows.length, 2);
});

test("IDs/URLs conflitantes não entram no lote", () => {
  assert.throws(() => core.selectRows([{id: "1", esporte: "Run", url: "https://evil.example/segments/1"}]));
  assert.throws(() => core.selectRows([{id: "1", esporte: "Run"}, {id: "1", esporte: "Ride"}]));
  assert.throws(() => core.selectRows([{id: "0", esporte: "Run"}]));
  assert.throws(() => core.parseCsv('id,esporte\n1,"Run\n'));
});

test("campos ausentes não viram zero; ciclismo exige opção", () => {
  assert.equal(core.requestedFields(sample(), 123, false).totalAthletes, 0);
  for (const key of ["location", "totalAthletes", "totalEfforts", "measurements"]) {
    const value = sample();
    delete value[key];
    assert.throws(() => core.requestedFields(value, 123, false));
  }
  const ride = sample(); ride.metadata.activityType = "Ride";
  assert.throws(() => core.requestedFields(ride, 123, false));
  assert.equal(core.requestedFields(ride, 123, true).measurements.distance, 1234.5);
});

test("leaderboard exige total inteiro e um único array de objetos", () => {
  assert.equal(core.leaderboardPage({totalCount: 0, entries: []}).total, 0);
  assert.throws(() => core.leaderboardPage({totalCount: null, entries: []}));
  assert.throws(() => core.leaderboardPage({totalCount: 1, entries: [], results: []}));
  assert.throws(() => core.leaderboardPage({totalCount: 1, entries: [null]}));
});

test("ranking usa chave leaderboard no HTML autenticado observado", () => {
  const page = core.leaderboardPage({totalCount: 1, leaderboard: [{athleteId: 7, extra: "ok"}]});
  assert.equal(page.key, "leaderboard");
  assert.equal(page.entries[0].extra, "ok");
});
