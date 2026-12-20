const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const html = fs.readFileSync('demo.html', 'utf8')
const expected = JSON.parse(fs.readFileSync('run.json', 'utf8'))
assert.equal(require('node:crypto').createHash('sha256').update(html).digest('hex'),
             expected.execution.sourceHtmlSha256)
delete expected.execution // Original runner metadata, outside the UI export
const buttons = {}
function element() {
  return {addEventListener(type, fn) { this.click = fn }, setAttribute(){},
          append(){}, appendChild(){}, replaceChildren(){}, classList:{toggle(){}}}
}
const document = {getElementById(id) { return buttons[id] ??= element() },
                  createElement: element}
const context = vm.createContext({document, structuredClone})
vm.runInContext(html.split('<script>')[1].split('</script>')[0], context)
for (const id of ['presetA','crash','restore','pause','revoke','resume']) {
  assert.ok(!buttons[id].disabled, id)
  buttons[id].click()
}
const actual = JSON.parse(vm.runInContext('JSON.stringify(evidence())', context))
assert.deepEqual(actual, expected)
assert.equal(actual.lanes.flawed.effectCommits.length, 1)
assert.equal(actual.lanes.current.effectCommits.length, 0)
assert.equal(actual.lanes.current.decisions[0].reason, 'REVOKED')
console.log('PASS | full export matched | historical 1 | current 0')
