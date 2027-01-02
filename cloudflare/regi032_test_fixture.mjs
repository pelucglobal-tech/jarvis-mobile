import { PILOT_MODEL } from "./regi032_durable_guard.mjs";
export function makePilotFixture(baseDb, overrides = {}) {
  const id = "a".repeat(32), now = Date.now();
  const state = { row: { lease_id:id, model:PILOT_MODEL, cap:3, issued_at:now-1000,
    expires_at:now+600000, last_seen:now-1000, used:0, stopped:0, nonce:null }, errors:{} };
  const db = {
    prepare(sql) {
      if (!sql.includes("regi032_leases")) {
        if (!baseDb) throw Error("Unexpected non-pilot query");
        return baseDb.prepare(sql);
      }
      return { bind(...args) {
        const row = state.row;
        const result = changes => ({success:true,meta:{changes}});
        return {
          async first() {
            if (state.errors.read) throw Error("fixture read");
            return row && args[0]===row.lease_id ? {...row}:null;
          },
          async run() {
            if (sql.includes("used=used+1")) {
              if (state.errors.claim) throw Error("fixture claim");
              const [nonce,now,id,model,seen,expires]=args;
              if (!row || row.lease_id!==id || row.model!==model || !Number.isInteger(row.cap) || row.cap<1 || row.cap>3
                || !Number.isInteger(row.issued_at) || row.issued_at<0 || !Number.isInteger(row.expires_at)
                || row.expires_at<=row.issued_at || row.expires_at-row.issued_at>900000
                || !Number.isInteger(row.last_seen) || row.last_seen<row.issued_at || row.last_seen>=row.expires_at
                || row.last_seen>seen || row.expires_at<=expires || !Number.isInteger(row.used) || row.used<0 || row.used>=row.cap
                || row.stopped!==0 || row.nonce!==null) return result(0);
              row.used++;row.nonce=nonce;row.last_seen=now;return result(1);
            }
            if (sql.includes("nonce=NULL")) {
              if (state.errors.finish) throw Error("fixture finish");
              const [now,id,nonce,seen,expires]=args;
              if (!row || row.lease_id!==id || row.nonce!==nonce || row.stopped!==0 || row.last_seen>seen || row.expires_at<=expires) return result(0);
              row.nonce=null;row.last_seen=now;return result(1);
            }
            if (sql.includes("SET stopped=1")) {
              if (state.errors.stop) throw Error("fixture stop");
              if (!row || row.lease_id!==args[0]) return result(0);
              row.stopped=1;return result(1);
            }
            throw Error("Unexpected pilot SQL");
          }
        };
      }};
    },
    batch(...args) {return baseDb.batch(...args);}
  };
  return {state,env:{REGI_CLOUDFLARE_AI_ENABLED:"true", REGI_CLOUDFLARE_AI_FREE_CONFIRMED:"true",
    REGI_CLOUDFLARE_AI_PILOT_APPROVED:"true",REGI_CLOUDFLARE_AI_LEASE_ID:id,REGI_DB:db,
    AI:{async run(){throw Error("Supply explicit mock");}}, ...overrides}};
}
