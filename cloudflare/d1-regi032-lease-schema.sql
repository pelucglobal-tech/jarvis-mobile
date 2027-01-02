-- Optional isolated pilot lease schema; no automatic insertion, renewal or reset.
CREATE TABLE IF NOT EXISTS regi032_leases (
  lease_id TEXT PRIMARY KEY NOT NULL CHECK(length(lease_id)=32 AND lease_id NOT GLOB '*[^0-9a-f]*'),
  model TEXT NOT NULL CHECK(model='@cf/zai-org/glm-4.7-flash'),
  cap INTEGER NOT NULL CHECK(typeof(cap)='integer' AND cap BETWEEN 1 AND 3),
  issued_at INTEGER NOT NULL CHECK(typeof(issued_at)='integer' AND issued_at>=0),
  expires_at INTEGER NOT NULL CHECK(typeof(expires_at)='integer' AND expires_at>issued_at AND expires_at-issued_at<=900000),
  last_seen INTEGER NOT NULL CHECK(typeof(last_seen)='integer' AND last_seen>=issued_at AND last_seen<expires_at),
  used INTEGER NOT NULL DEFAULT 0 CHECK(typeof(used)='integer' AND used BETWEEN 0 AND cap),
  stopped INTEGER NOT NULL DEFAULT 0 CHECK(typeof(stopped)='integer' AND stopped IN (0,1)),
  nonce TEXT CHECK(nonce IS NULL OR (length(nonce)=32 AND nonce NOT GLOB '*[^0-9a-f]*' AND used>0))
);

-- No accidental renewal, refund, or resurrection through ordinary UPDATE.
CREATE TRIGGER IF NOT EXISTS regi032_lease_no_reset
BEFORE UPDATE ON regi032_leases
WHEN NEW.lease_id<>OLD.lease_id OR NEW.model<>OLD.model OR NEW.cap<>OLD.cap
  OR NEW.issued_at<>OLD.issued_at OR NEW.expires_at<>OLD.expires_at
  OR NEW.last_seen<OLD.last_seen OR NEW.used<OLD.used OR NEW.used>OLD.used+1
  OR NEW.stopped<OLD.stopped
BEGIN
  SELECT RAISE(ABORT,'regi032_lease_immutable_or_monotonic');
END;
