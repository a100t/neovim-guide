local E=dofile('engine.lua')
local function run()
  local total=0
  for _,file in ipairs({'deck.json','traces.json','ranges.json'}) do
    local cases=vim.json.decode(table.concat(vim.fn.readfile(file),'\n'))
    for _,c in ipairs(cases) do
      local actual=E.measure(c)
      assert(actual.start==c.start,c.id..' setup')
      assert(vim.deep_equal(c.path,actual.path),c.id..' motion endpoint: '..actual.finish..' expected '..c.target)
      if c.range then assert(c.yank==actual.yank and c.kind==actual.kind,c.id..' range') end
      total=total+1
    end
  end
  print(total..' verified fixtures')
end
local ok,msg=pcall(run)
if not ok then print(msg); vim.cmd('cquit 1') end
vim.cmd('qa!')
