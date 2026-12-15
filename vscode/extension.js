const vscode = require('vscode');
const fs = require('fs');
const path = require('path');
const os = require('os');

const dir = path.join(process.platform === 'win32' ? process.env.LOCALAPPDATA :
  path.join(os.homedir(),'Library','Application Support'), 'AgentShelf', 'editor');
const viewType = 'chatgpt.conversationEditor';
const uuid = /^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/;
exports.activate = context => {
  fs.mkdirSync(dir, {recursive:true, mode:0o700});
  const token = require('crypto').randomUUID();
  const active = path.join(dir,'active');
  const focus = () => {
    if (vscode.window.state.focused) fs.writeFileSync(active, token);
  };
  focus();
  context.subscriptions.push(vscode.window.onDidChangeWindowState(focus));
  let queue = Promise.resolve();
  async function show(thread, request) {
    let result = 'failed';
    try {
      const ext = vscode.extensions.getExtension('openai.chatgpt');
      if (!ext) throw new Error('Codex extension unavailable');
      await ext.activate();
      const uri = vscode.Uri.from({scheme:'openai-codex', authority:'route', path:'/local/'+thread});
      await vscode.commands.executeCommand('vscode.openWith',uri,viewType,{
        viewColumn:vscode.ViewColumn.Active, preserveFocus:false, preview:false
      });
      for(let i=0;i<40;i++){
        const tab=vscode.window.tabGroups.activeTabGroup.activeTab;
        if(tab?.input?.viewType===viewType && tab.input.uri.toString()===uri.toString()){
          result='opened';break;
        }
        await new Promise(resolve=>setTimeout(resolve,100));
      }
    } catch(err) {
      vscode.window.showErrorMessage('AgentShelf 无法打开对话，请检查 Codex 扩展是否已启用。');
    } finally {
      fs.writeFileSync(path.join(dir,request+'.result'),result);
    }
  }
  function check() {
    try {
      if (!vscode.window.state.focused && fs.readFileSync(active,'utf8')!==token) return;
      for (const name of fs.readdirSync(dir)) {
        if(!/^[a-f0-9]{32}\.request$/.test(name)) continue;
        const file=path.join(dir,name);
        const stat=fs.lstatSync(file);
        if(!stat.isFile() || stat.size!==36)continue;
        const thread=fs.readFileSync(file,'utf8');
        fs.unlinkSync(file);
        if(uuid.test(thread) && Date.now()-stat.mtimeMs < 10000)
          queue=queue.then(()=>show(thread,name.slice(0,32))).catch(()=>{});
      }
    } catch(err) { if(err.code!=='ENOENT') console.warn('AgentShelf request failed',err.code); }
  }
  const watcher=fs.watch(dir,(_,name)=>{if(!name || name.endsWith('.request'))check();});
  context.subscriptions.push({dispose(){watcher.close();}});
  context.subscriptions.push(vscode.window.onDidChangeWindowState(check));
  check();
};
