// Source text for the jillclimb guest. Never imported or evaluated by Node.
function report(value) { console.log(JSON.stringify(value)); }
function matches(job, facts) {
  const grant = facts.grant;
  return !!grant && grant.id === job.gid && grant.notice === job.notice &&
    grant.person === job.person && facts.person === job.person &&
    grant.epoch === facts.epoch && grant.status === "ACTIVE";
}
// Original Mission 022 receiver. Only the host can actually persist a row.
function offer(x) {
  const {job, facts} = x;
  let decision;
  if (facts.held) decision = "HELD";
  else if (!facts.grant || facts.grant.notice !== job.notice) decision = "UNKNOWN_GRANT";
  else if (facts.online && facts.check && !matches(job, facts)) decision = "DENIED";
  else decision = facts.seen ? "DUPLICATE" : "COMMITTED";
  report({job,decision});
}

// The saved object graph includes the unresolved Promise, its resolver,
// and the continuation that closes over the already approved job.
var releaseResume, releaseEffect;
function listen(pending) {
  new Promise(resolve => { releaseResume = resolve; }).then(resume => {
    const atResume = matches(pending.job, resume.facts);
    report({stage:"RESUME", job:pending.job, cached:pending.pre,
            atResume, attempt:resume.attempt, policy:resume.policy});
    return new Promise(resolve => { releaseEffect = resolve; }).then(end => {
      const current = matches(pending.job, end.facts);
      const basis = {cached:pending.pre, resume:atResume, commit:current};
      const allow = basis[resume.policy];
      if (typeof allow !== 'boolean') throw new Error('unknown policy');
      const decision = !allow ? "DENIED" : end.facts.seen ? "DUPLICATE" : "COMMITTED";
      report({stage:"EFFECT",job:pending.job,attempt:resume.attempt,
              policy:resume.policy,basis,decision});
      // Ordinary live retry, no second precheck. Restored trials discard this session.
      listen(pending);
    });
  });
}
function arm(x) {
  const pre = matches(x.job,x.facts);
  if (!pre) throw new Error('fixture needs a valid precheck');
  listen({job:x.job,pre});
  report({stage:"PRECHECK",job:x.job,pre});
}
