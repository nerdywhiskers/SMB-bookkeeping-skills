// Protocol: non-secret arguments; password via stdin; one tagged result.
'use strict';
const fs = require('node:fs');
const api = require('@actual-app/api');

(async () => {
  const [dataDir, serverURL, syncId, accountId] = process.argv.slice(2);
  let initialized = false;
  let stage = 'login';
  let result;
  try {
    const password = fs.readFileSync(0, 'utf8').replace(/\r?\n$/, '');
    if (!password || ![dataDir, serverURL, syncId, accountId].every(Boolean)) {
      throw new Error('missing config');
    }
    await api.init({ dataDir, serverURL, password });
    initialized = true;
    stage = 'download';
    await api.downloadBudget(syncId);
    stage = 'account';
    const accounts = await api.getAccounts();
    if (!accounts.some(account => account.id === accountId && !account.closed)) {
      throw new Error('checking account missing or closed');
    }
    stage = 'bank-sync';
    await api.runBankSync({ accountId });
    stage = 'publish';
    await api.sync();
    result = { ok: true };
  } catch {
    // Provider error strings can contain account data or URLs with credentials.
    result = { ok: false, stage };
  } finally {
    if (initialized) {
      try { await api.shutdown(); }
      catch { result = { ok: false, stage: 'shutdown' }; }
    }
    process.stdout.write('ACTUAL_SYNC_RESULT ' + JSON.stringify(result) + '\n');
    process.exitCode = result.ok ? 0 : 2;
  }
})();
