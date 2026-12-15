const vscode = require('vscode');
const fs = require('fs');
const path = require('path');
const os = require('os');

const dir = path.join(process.platform === 'win32' ? process.env.LOCALAPPDATA :
  path.join(os.homedir(),'Library','Application Support'), 'AgentPulse', 'editor');
const viewType = 'chatgpt.conversationEditor';
const uuid = /^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/;
async function openThread(api, thread) {
  const groups = api.window.tabGroups;
  const target = api.Uri.from({scheme:'openai-codex', authority:'route', path:'/local/'+thread});
  const matches = tab => tab?.input?.viewType === viewType &&
    tab.input.uri?.scheme === target.scheme && tab.input.uri.authority === target.authority &&
    tab.input.uri.path === target.path;
  if (matches(groups.activeTabGroup.activeTab)) return;
  // Prefer the current split, then search the other groups in this window.
  for (const group of new Set([groups.activeTabGroup, ...groups.all])) {
    const existing = group.tabs.find(matches);
    if (!existing) continue;
    await api.commands.executeCommand('vscode.openWith', existing.input.uri, viewType, {
      viewColumn: group.viewColumn, preserveFocus: false
    });
    return confirmActive();
  }
  await api.commands.executeCommand('vscode.openWith', target, viewType, {
    viewColumn: api.ViewColumn.Active, preserveFocus: false, preview: false
  });
  return confirmActive();

  async function confirmActive() {
    for (let i = 0; i < 40; i++) {
      if (matches(groups.activeTabGroup.activeTab)) return;
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    throw new Error('Conversation tab did not gain focus');
  }
}
exports.openThread = openThread;
function createReader(api, context) {
  const scheme = 'agentpulse';
  const contents = new Map();
  const updated = new api.EventEmitter();
  context.subscriptions.push(updated,
    api.workspace.registerTextDocumentContentProvider(scheme, {
      onDidChange: updated.event,
      provideTextDocumentContent: uri => contents.get(uri.path) ?? '请从 AgentPulse 重新打开对话。'
    }),
    api.workspace.onDidCloseTextDocument(doc => {
      if (doc.uri.scheme === scheme) contents.delete(doc.uri.path);
    }));
  return async ({id, text}) => {
    if (typeof id !== 'string' || !/^[a-f0-9]{64}$/.test(id) || typeof text !== 'string' || !text)
      throw new Error('Invalid preview');
    const uri = api.Uri.from({scheme, path:'/'+id+'/对话记录-'+id.slice(0,8)+'.txt'});
    const groups = api.window.tabGroups;
    const matches = tab => tab?.input?.uri?.scheme === scheme && tab.input.uri.path === uri.path;
    const group = [groups.activeTabGroup, ...groups.all].find(g => g.tabs.some(matches));
    contents.set(uri.path, text);
    updated.fire(uri);
    const doc = await api.workspace.openTextDocument(uri);
    await api.window.showTextDocument(doc, {
      viewColumn: group?.viewColumn ?? api.ViewColumn.Active, preview:false, preserveFocus:false
    });
    if (api.window.activeTextEditor?.document !== doc) throw new Error('Preview did not gain focus');
  };
}
exports.createReader = createReader;
exports.activate = context => {
  const read = createReader(vscode, context);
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
      if (uuid.test(thread)) {
        const ext = vscode.extensions.getExtension('openai.chatgpt');
        if (!ext) throw new Error('Codex extension unavailable');
        await ext.activate();
        await openThread(vscode, thread);
      } else {
        await read(JSON.parse(thread));
      }
      result = 'opened';
    } catch(err) {
      vscode.window.showErrorMessage('AgentPulse 无法打开对话，请检查相应扩展是否已启用。');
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
        if(!stat.isFile() || stat.size>8*1024*1024)continue;
        const thread=fs.readFileSync(file,'utf8');
        fs.unlinkSync(file);
        if(Date.now()-stat.mtimeMs < 10000)
          queue=queue.then(()=>show(thread,name.slice(0,32))).catch(()=>{});
      }
    } catch(err) { if(err.code!=='ENOENT') console.warn('AgentPulse request failed',err.code); }
  }
  const watcher=fs.watch(dir,(_,name)=>{if(!name || name.endsWith('.request'))check();});
  context.subscriptions.push({dispose(){watcher.close();}});
  context.subscriptions.push(vscode.window.onDidChangeWindowState(check));
  check();
};
