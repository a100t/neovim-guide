-- Run on the archive extracted into a fresh temporary directory.
local function test()
  local e=dofile('engine.lua')
  local cards=vim.json.decode(table.concat(vim.fn.readfile('deck.json'),'\n'))
  local home=vim.api.nvim_get_current_buf()
  local function status()
    return table.concat(vim.api.nvim_buf_get_lines(home,0,-1,false),' ')
  end
  dofile('practice.lua')
  if vim.env.MOTION_REVIEW=='yes' then
    vim.cmd('Review')
    assert(status():find('14.1',1,true),status())
    e.motion('w');vim.cmd('Check');vim.cmd('Advance')
    assert(status():find('Pending: 0',1,true),status())
    vim.cmd('Exam 2');vim.cmd('Advance');vim.cmd('Advance')
    assert(status():find('First try: 0/2',1,true),status())
    return
  end
  for _,c in ipairs(cards) do
    vim.cmd('Card '..c.id)
    assert(e.pos()==c.start,c.id..' start')
    assert(not vim.bo.modifiable,c.id..' should be read only')
    e.motion(c.keys)
    assert(e.pos()==c.target,c.id..' after '..c.keys..' '..e.pos()..' expected '..c.target)
  end
  vim.cmd('Drill 14');vim.cmd('Check');vim.cmd('Again');e.motion('w');vim.cmd('Check')
  assert(status():find('Reached 1:5',1,true),status())
  assert(vim.fn.maparg('w','n')=='','w was mapped')
end
local ok,msg=pcall(test)
if not ok then print(msg); vim.cmd('cquit 1') end
vim.cmd('qa!')
