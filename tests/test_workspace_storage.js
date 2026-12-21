"use strict";
const assert=require("node:assert/strict");
const {test}=require("node:test");
const {NurseScholarStorage}=require("../workspace_storage.js");
const A="11111111-1111-4111-8111-111111111111";
const B="22222222-2222-4222-8222-222222222222";
function storage(){
  const m=new Map();
  return {get length(){return m.size},key(i){return [...m.keys()][i]??null},
    getItem(k){return m.get(k)??null},setItem(k,v){m.set(k,String(v))},removeItem(k){m.delete(k)}};
}
test("offline drafts preserved separately",()=>{
  const l=storage(),s=storage();
  l.setItem("ns-projects","legacy");
  const online=NurseScholarStorage.create(false,l,s);
  assert.equal(online.getItem("ns-projects"),null);
  online.setOwner(A);
  assert.equal(online.getItem("ns-projects"),null);
  online.setItem("ns-projects","online");
  assert.equal(l.getItem("ns-projects"),"legacy");
  assert.equal(NurseScholarStorage.create(true,l,s).getItem("ns-projects"),"legacy");
});
test("locked before identity established",()=>{
  const w=NurseScholarStorage.create(false,storage(),storage());
  assert.equal(w.getItem("ns-plan"),null);
  assert.throws(()=>w.setItem("ns-plan","private"));
  assert.throws(()=>w.setOwner("invalid"));
});
test("account switch clears previous drafts",()=>{
  const l=storage(),s=storage(),w=NurseScholarStorage.create(false,l,s);
  w.setOwner(A);w.setItem("ns-projects","A only");
  w.setOwner(B);assert.equal(w.getItem("ns-projects"),null);
  w.setItem("ns-projects","B only");
  w.setOwner(A);assert.equal(w.getItem("ns-projects"),null);
});
test("reload recovers same account only after identity",()=>{
  const l=storage(),s=storage(),w=NurseScholarStorage.create(false,l,s);
  w.setOwner(A);w.setItem("ns-plan","plan");
  const next=NurseScholarStorage.create(false,l,s);
  assert.equal(next.getItem("ns-plan"),null);
  next.setOwner(A);assert.equal(next.getItem("ns-plan"),"plan");
});
test("sign-out clears workspace but preserves unrelated storage",()=>{
  const l=storage(),s=storage(),w=NurseScholarStorage.create(false,l,s);
  s.setItem("unrelated","keep");w.setOwner(A);
  for(const key of NurseScholarStorage.keys)w.setItem(key,"sample");
  w.setOwner(null);
  assert.equal(s.length,1);assert.equal(s.getItem("unrelated"),"keep");
  assert.equal(w.getItem("ns-projects"),null);
});
test("reject unknown workspace keys",()=>{
  const w=NurseScholarStorage.create(false,storage(),storage());
  w.setOwner(A);assert.throws(()=>w.setItem("unrelated","bad"));
});
