"use strict";

// Each slot owns its latest request. A render can start another request
// in the same slot, for example when loading a conclusion and its proof.
function createRequests(source, report) {
  const pending = new Map();

  function cancel(prefix) {
    for (const [slot, job] of pending) {
      if (slot.startsWith(prefix)) job.abort();
    }
  }

  async function request(slot, params, render) {
    pending.get(slot)?.abort();
    const token = new AbortController();
    pending.set(slot, token);
    try {
      const url = "/api?" + new URLSearchParams({src:source(),...params});
      const result = await fetch(url, {signal:token.signal, cache:"no-store"});
      if (!result.ok) throw Error("Request incomplete (" + result.status + ")");
      const data = await result.json();
      if (!token.signal.aborted) render(data);
    } catch (err) {
      if (!token.signal.aborted) report(err.message + ". Coverage incomplete.");
    } finally {
      if (pending.get(slot) === token) pending.delete(slot);
    }
  }
  return {request, cancel, get size(){return pending.size;}};
}
