import sqlite3, json, time
class Store:
    def __init__(self,path="qtrust.db"):
        self.path=path
        with self._db() as c:
            c.execute("CREATE TABLE IF NOT EXISTS seen (transaction_id TEXT PRIMARY KEY, seen_at INTEGER NOT NULL)")
            c.execute("CREATE TABLE IF NOT EXISTS incidents (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at INTEGER NOT NULL, verdict TEXT, score INTEGER, payload TEXT, ai_triage TEXT)")
    def _db(self): return sqlite3.connect(self.path)
    def mark_seen(self,txid):
        with self._db() as c:
            cur=c.execute("INSERT OR IGNORE INTO seen VALUES (?,?)",(str(txid),int(time.time())))
            return cur.rowcount==0
    def add_incident(self,verdict,score,payload,ai_triage=None):
        with self._db() as c:
            c.execute("INSERT INTO incidents(created_at,verdict,score,payload,ai_triage) VALUES(?,?,?,?,?)",
                (int(time.time()),verdict,int(score),json.dumps(payload,ensure_ascii=False,default=str),
                 json.dumps(ai_triage,ensure_ascii=False) if ai_triage else None))
    def recent(self,limit=50):
        with self._db() as c:
            rows=c.execute("SELECT id,created_at,verdict,score,payload,ai_triage FROM incidents ORDER BY id DESC LIMIT ?",(limit,)).fetchall()
        out=[]
        for r in rows:
            out.append({"id":r[0],"created_at":r[1],"verdict":r[2],"score":r[3],
                        "payload":json.loads(r[4]),"ai_triage":json.loads(r[5]) if r[5] else None})
        return out
