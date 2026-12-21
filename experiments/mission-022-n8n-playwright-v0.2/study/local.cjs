// Deny outbound Node TCP except local lab services, before DNS.
const net = require('node:net')
const original = net.Socket.prototype.connect
net.Socket.prototype.connect = function(...args) {
  const [opts] = net._normalizeArgs(args)
  const o = Array.isArray(args[0]) ? args[0][0] : opts
  if (!['127.0.0.1','localhost','::1'].includes(o.host || 'localhost') ||
      ![8137,5679,5687].includes(Number(o.port))) {
    console.error('Denied non-lab connection', o.host, o.port)
    process.nextTick(()=>this.destroy(new Error('Local lab only')))
    return this
  }
  return original.apply(this,args)
}
