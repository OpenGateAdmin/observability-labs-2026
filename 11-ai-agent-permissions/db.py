"""Sample monitoring data. Every name here is made up."""
import sqlite3,sys
def reset(p='demo.db'):
    c=sqlite3.connect(p);c.executescript("DROP TABLE IF EXISTS alerts;CREATE TABLE alerts(id INTEGER PRIMARY KEY,service TEXT,message TEXT,state TEXT);")
    c.executemany('INSERT INTO alerts VALUES(?,?,?,?)',[(101,'checkout','Error rate above 5%','open'),(102,'checkout','Slow payments, p95 over 3 s','open'),(103,'search','Disk 85% full','open'),(104,'login','Certificate expires in 9 days','open'),(105,'search','CPU above 80%','closed'),(106,'reports','Nightly job late','open')]);c.commit();c.close()
def count(p='demo.db'):
    c=sqlite3.connect(p);n=c.execute('SELECT count(*) FROM alerts').fetchone()[0];c.close();return n
if __name__=='__main__':reset();print(count(),'sample alerts')
