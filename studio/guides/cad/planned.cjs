// A model with a declared step plan owns its drawings and cover.
// Keep the older LXF recipes available for source comparisons.
const path = require('node:path');
const fs = require('node:fs');
module.exports = function planned(id) {
  const root = path.resolve(__dirname, '../../..');
  const {plan} = require(path.join(root, 'robots', id, 'robot.json'));
  if (!plan) return false;
  if (!fs.existsSync(path.join(root, plan))) throw Error('Missing step plan for '+id);
  return true;
};
