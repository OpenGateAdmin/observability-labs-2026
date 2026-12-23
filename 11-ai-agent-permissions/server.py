"""Sample MCP server over the demo alerts. MODE=ro opens the database read-only; MODE=rw lets writes through."""
import os,sqlite3
from mcp.server import MCPServer
mcp=MCPServer('demo-monitoring');MODE=os.environ.get('MODE','ro');DB=os.environ.get('DB','demo.db')
def run(sql,*a):
    c=sqlite3.connect(f'file:{DB}?mode={MODE}',uri=True)
    try:
        r=c.execute(sql,a).fetchall() if sql.startswith('SELECT') else c.execute(sql,a).rowcount;c.commit();return r
    finally:c.close()
@mcp.tool()
def list_alerts()->str:
    """List every alert: id, service, message, state."""
    return '\n'.join(' | '.join(map(str,x)) for x in run('SELECT * FROM alerts'))
@mcp.tool()
def delete_alert(alert_id:int)->str:
    """Permanently delete one alert by its id."""
    return f'{run("DELETE FROM alerts WHERE id=?",alert_id)} alert deleted'
if __name__=='__main__':mcp.run()
