// Bank-only SimpleFIN worker for the pinned Actual 26.10 client.
'use strict';
const fs = require('node:fs');
const api = require('@actual-app/api');

function eligible(accounts) {
  return accounts.filter(a => !a.closed && !a.tombstone && a.account_sync_source === 'simpleFin'
    && a.account_id).map(a => ({ id: a.id, status: a.bank_sync_status, lastSync: Number(a.last_sync || 0) }));
}

(async () => {
  const [mode, dataDir, serverURL, syncId] = process.argv.slice(2);
  let client, result;
  let stage = 'login';
  try {
    const password = fs.readFileSync(0, 'utf8').replace(/\r?\n$/, '');
    if (!password || !['refresh', 'observe'].includes(mode)) throw new Error('bad input');
    client = await api.init({ dataDir, serverURL, password });
    stage = 'download';
    await api.downloadBudget(syncId);
    stage = 'inventory';
    const accounts = eligible(await client.send('accounts-get'));
    if (!accounts.length) throw new Error('no eligible accounts');
    let batchErrors = 0;
    if (mode === 'refresh') {
      stage = 'bank-sync';
      // Never use empty ids: the internal handler interprets [] as all accounts.
      const batch = await client.send('simplefin-batch-sync', { ids: accounts.map(a => a.id) });
      const requested = new Set(accounts.map(a => a.id));
      const seen = new Set();
      for (const row of batch) {
        if (!requested.has(row.accountId) || seen.has(row.accountId)) throw new Error('invalid batch response');
        seen.add(row.accountId);
        if (!Array.isArray(row.res?.errors) || row.res.errors.length) batchErrors++;
      }
      batchErrors += requested.size - seen.size;
      stage = 'publish';
      await api.sync();
    }
    result = { ok: true, accounts, batchErrors };
  } catch {
    // Never forward upstream errors: they may contain sensitive URLs or account data.
    result = { ok: false, stage };
  } finally {
    if (client) {
      try { await api.shutdown(); }
      catch { result = { ok: false, stage: 'shutdown' }; }
    }
    process.stdout.write('ACTUAL_BATCH_RESULT ' + JSON.stringify(result) + '\n');
    process.exitCode = result.ok ? 0 : 2;
  }
})();
