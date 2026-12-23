// STARTER: one plain card per take. Replace with the real animation; see docs/style.md for the helpers.
Object.keys(S).forEach((k,i,a)=>{ if(i) rise("#sc_"+k,at(k,.04),{y:46}); if(a[i+1]) clear("#sc_"+k,at(a[i+1],-.22)); });
