// Muse Capacity Dashboard Ledger endpoint.
// Deploy as a web app: execute as "me", access "anyone".
// Fill in your own values below. Never commit the real token.
const TOKEN = "REPLACE_WITH_YOUR_OWN_RANDOM_TOKEN";
const SPREADSHEET_ID = "REPLACE_WITH_YOUR_SPREADSHEET_ID";
const SHEET_NAME = "Sheet1";
const FIELDS = [
  "measured_at_local", "total_bytes", "used_bytes", "free_bytes",
  "used_percent", "home_bytes", "workspace_bytes", "user_uploads_bytes",
  "your_files_bytes", "browser_snapshots_bytes", "agents_bytes",
  "memory_bytes"
];

function jsonOut(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function doGet() {
  return jsonOut({ ok: true, service: "muse-capacity-dashboard" });
}

function doPost(e) {
  const body = JSON.parse(e.postData.contents);
  if (body.token !== TOKEN) return jsonOut({ ok: false, error: "bad token" });
  const row = body.row || {};
  for (const f of FIELDS.slice(1)) {
    if (typeof row[f] !== "number" || !isFinite(row[f])) {
      return jsonOut({ ok: false, error: "bad field " + f });
    }
  }
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const sheet = SpreadsheetApp.openById(SPREADSHEET_ID).getSheetByName(SHEET_NAME);
    sheet.appendRow(FIELDS.map(f => row[f]));
    return jsonOut({ ok: true, row: sheet.getLastRow(), measured_at_local: row.measured_at_local });
  } finally {
    lock.releaseLock();
  }
}
