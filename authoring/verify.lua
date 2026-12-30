local function run()
  local engine=dofile('authoring/engine.lua')
  local cases=vim.json.decode(table.concat(vim.fn.readfile(vim.env.MOTION_IN),'\n'))
  local profile={version=vim.fn.execute('version'):match('NVIM [^\n\r]+'),sol=vim.o.startofline,
    whichwrap=vim.o.whichwrap,wrapscan=vim.o.wrapscan,keyword=vim.o.iskeyword}
  local rows={}
  for _,c in ipairs(cases) do
    local ok,value=pcall(engine.measure,c)
    if not ok then value={error=tostring(value)} end
    table.insert(rows,value)
  end
  vim.fn.writefile({vim.json.encode({profile=profile,rows=rows})},vim.env.MOTION_OUT)
end
local ok,err=pcall(run)
if not ok then print(err); vim.cmd('cquit 1') end
vim.cmd('qa!')
