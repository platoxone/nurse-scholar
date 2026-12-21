/* Workspace storage: offline legacy drafts; HTTPS staging tab/account drafts.
 * Not a security boundary against anyone with access to the browser profile.
 */
(function(root){
  "use strict";
  const keys=["ns-projects","ns-plan","ns-evidence-v5"];
  function create(offline, local, session){
    let owner=null;
    const prefix="ns-tab-workspace:";
    const valid=id=>typeof id==="string" && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id);
    function removeTabDrafts(keep=null){
      for(let i=session.length-1;i>=0;i--){
        const key=session.key(i);
        if(key && key.startsWith(prefix) && (!keep || !key.startsWith(prefix+keep+":"))) session.removeItem(key);
      }
    }
    function setOwner(id){
      if(offline) return;
      if(id!==null && !valid(id)) throw Error("Invalid account identity");
      removeTabDrafts(id);
      owner=id;
    }
    function address(key){
      if(!keys.includes(key)) throw Error("Unknown workspace field");
      if(offline) return [local,key];
      if(!owner) throw Error("Sign in before editing this workspace");
      return [session,prefix+owner+":"+key];
    }
    return {
      setOwner,
      getItem(key){if(!offline&&!owner) return null;const [store,k]=address(key);return store.getItem(k)},
      setItem(key,value){const [store,k]=address(key);store.setItem(k,value)},
      removeItem(key){const [store,k]=address(key);store.removeItem(k)}
    };
  }
  root.NurseScholarStorage={create,keys};
})(typeof module!=="undefined" && module.exports ? module.exports : globalThis);
