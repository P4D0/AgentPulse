const assert = require('node:assert/strict');
const Module = require('node:module');
const original = Module._load;
Module._load = (id, ...args) => id === 'vscode' ? {} : original(id, ...args);
const {openThread} = require('../vscode/extension');
Module._load = original;
const thread = '12345678-1234-4123-8123-123456789abc';
const viewType = 'chatgpt.conversationEditor';
const uri = {scheme:'openai-codex', authority:'route', path:'/local/'+thread, query:'panel=1'};
const tab = {input:{viewType, uri}};
const other = {input:{viewType, uri:{...uri,path:'/local/other'}}};
const left = {viewColumn:1, tabs:[other], activeTab:other};
const right = {viewColumn:2, tabs:[tab]};
const groups = {activeTabGroup:left, all:[left,right]};
const calls = [];
const api = {window:{tabGroups:groups}, Uri:{from:x=>x}, ViewColumn:{Active:-1},
  commands:{executeCommand(name, resource, type, options) {
    assert.equal(name, 'vscode.openWith');
    assert.equal(type, viewType);
    calls.push({resource,options});
    const group = groups.all.find(g=>g.viewColumn===options.viewColumn) || groups.activeTabGroup;
    groups.activeTabGroup = group;
    group.activeTab = {input:{viewType,uri:resource}};
  }}
};
(async()=>{
  await openThread(api,thread);
  assert.equal(calls[0].options.viewColumn,2);
  assert.equal(calls[0].resource,uri);
  await openThread(api,thread);
  assert.equal(calls.length,1);
  right.tabs = [other];
  right.activeTab = other;
  await openThread(api,thread);
  assert.equal(calls[1].options.viewColumn,-1);
  assert.equal(calls[1].options.preview,false);
  assert.equal(calls[1].resource.path, uri.path);
  console.log('Split reuse, active tab and new editor passed');
})().catch(err=>{console.error(err);process.exitCode=1});
