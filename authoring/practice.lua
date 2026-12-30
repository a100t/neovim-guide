-- Run in a fresh --clean instance, with an empty initial window.
local api=vim.api
local root=vim.fn.fnamemodify(debug.getinfo(1,'S').source:sub(2),':p:h')..'/'
local E=dofile(root..'engine.lua')
local deck=vim.json.decode(table.concat(vim.fn.readfile(root..'deck.json'),'\n'))
local ns=api.nvim_create_namespace('motion_target')
local ids,misses={},{}
for _,c in ipairs(deck) do ids[c.id]=c end
local path=root..'@EDITION@-missed.txt'
if vim.fn.filereadable(path)==1 then
  for _,id in ipairs(vim.fn.readfile(path)) do if ids[id] then misses[id]=true end end
end
local home=api.nvim_get_current_buf()
assert(vim.bo[home].buftype=='' and not vim.bo[home].modified and api.nvim_buf_get_name(home)=='',
  'Please start an empty clean Neovim instance as shown in README.md.')
assert(vim.o.columns>=52 and vim.o.lines>=24,'Use a terminal with at least 52 columns by 24 rows.')
vim.bo[home].buftype='nofile'
vim.bo[home].swapfile=false
vim.wo.wrap=false
local win,buf,queue,idx,score,current,exam,attempted,history,boardrow,boardheight
api.nvim_set_hl(0,'MotionGoal',{fg='#10283b',bg='#7ff3bc',bold=true})
api.nvim_set_hl(0,'MotionHeading',{fg='#ffd56d',bold=true})
local function wrap(s)
  local rows,line={},''
  for word in s:gmatch('%S+') do
    if #line+#word+1>math.min(vim.o.columns-5,82) then rows[#rows+1]='  '..line;line='' end
    line=line=='' and word or line..' '..word
  end
  rows[#rows+1]='  '..line
  return rows
end
local function panel(lines)
  vim.bo[home].modifiable=true
  api.nvim_buf_set_lines(home,0,-1,false,lines)
  vim.bo[home].modifiable=false
  api.nvim_buf_clear_namespace(home,ns,0,-1)
  for _,i in ipairs({0,2,boardrow and boardrow+boardheight+2 or 3}) do
    if i<#lines then api.nvim_buf_set_extmark(home,ns,i,0,{line_hl_group='MotionHeading'}) end
  end
end
local function display(msg)
  local c=current
  local lines={'  NEOVIM  /  MOTIONS    '..idx..' of '..#queue..'    '..c.id..'   '..(exam and 'Exam' or 'Practice'),'',
    '  '..c.title,'  Start '..c.start..'     Target '..c.target..'    line:column'}
  vim.list_extend(lines,wrap(c.prompt))
  if c.info~='' then vim.list_extend(lines,wrap(c.info)) end
  boardrow=#lines
  boardheight=c.width==40 and math.max(2,#c.lines) or c.height
  while #lines<boardrow+boardheight+2 do lines[#lines+1]='' end
  lines[#lines+1]='  :Check   :Again   :Reveal   :Advance   :HelpMoves'
  if msg then vim.list_extend(lines,wrap(msg)) end
  panel(lines)
end
local function present()
  if win and api.nvim_win_is_valid(win) then api.nvim_win_close(win,true) end
  current=queue[idx]
  if not current then
    local lines={'  SESSION COMPLETE','',('  First try: %d/%d    Pending: %d'):format(score,#queue,vim.tbl_count(misses)),
                 '  :Review   :Drill 1   :Shuffle 10   :Exam 12   :qa!',''}
    vim.list_extend(lines,history);panel(lines);return
  end
  display()
  win,buf=E.stage(current)
  assert(E.pos()==current.start,'Prepared position differs. Check Neovim defaults.')
  api.nvim_win_set_config(win,{relative='editor',row=boardrow,col=2,width=current.width,height=boardheight,border='single'})
  vim.bo[buf].modifiable=false
  local r,k=current.target:match('^(%d+):(%d+)$')
  r,k=tonumber(r),tonumber(k)
  local line=current.lines[r]
  local opts={hl_group='MotionGoal',end_col=math.min(k,#line),priority=300}
  if line=='' or line:sub(k,k)==' ' then
    opts.virt_text={{line=='' and '∅' or '·','MotionGoal'}}; opts.virt_text_pos='overlay'
  end
  api.nvim_buf_set_extmark(buf,ns,r-1,k-1,opts)
end
local function begin(list,test)
  if #list==0 then print('No matching cards. Try :Drill 1 or :Shuffle 10.');return end
  queue,idx,score,exam,attempted,history=list,1,0,test or false,false,{}
  present()
end
local function grade(ok)
  if attempted then return end
  attempted=true
  if ok then score=score+1;misses[current.id]=nil
  else
    misses[current.id]=true
    history[#history+1]='  '..current.id..'   '..current.keys..'   '..current.start..' -> '..current.target
  end
  local sorted=vim.tbl_keys(misses); table.sort(sorted); vim.fn.writefile(sorted,path)
end
local function advance()
  if not current then return end
  grade(false); idx=idx+1;attempted=false;present()
end
local function check()
  if not current or api.nvim_get_current_win()~=win then return end
  local pos=E.pos(); local ok=pos==current.target
  grade(ok)
  if exam then advance();return end
  display(ok and ('Reached '..pos..'. Model: '..current.keys..'. '..current.note) or
    ('At '..pos..', want '..current.target..'. Saved for review. Try :Again or :Reveal.'))
end
local function pick(n,shuffle,only_missed,test)
  local list={}
  for _,c in ipairs(deck) do
    if (only_missed and misses[c.id]) or (not only_missed and (shuffle or c.sheet==n)) then list[#list+1]=c end
  end
  if shuffle then
    for i=#list,2,-1 do local j=math.random(i); list[j],list[i]=list[i],list[j] end
    while #list>math.max(1,n or 10) do table.remove(list) end
  end
  begin(list,test)
end
local function cmd(name,nargs,f)
  api.nvim_create_user_command(name,function(opts) f(opts.args) end,{nargs=nargs})
end
cmd('Check',0,check)
cmd('Advance',0,advance)
cmd('Again',0,function() if current and not exam then present() end end)
cmd('Reveal',0,function()
  if current and not exam then grade(false);display('Model: '..current.keys..'. '..current.note) end
end)
cmd('Drill',1,function(n) pick(tonumber(n)) end)
cmd('Card',1,function(id) if ids[id] then begin({ids[id]}) else print('Use an ID such as :Card 14.2') end end)
cmd('Shuffle','?',function(n) pick(tonumber(n),true) end)
cmd('Exam','?',function(n) pick(tonumber(n),true,false,true) end)
cmd('Review',0,function() pick(nil,false,true) end)
cmd('HelpMoves',0,function()
  if current then display('Move to green. :Check scores the endpoint. :Advance skips. :Drill 14, :Card 14.2, :Shuffle 10, :Exam 10 or :Review starts a new session. :qa! exits.') end
end)
math.randomseed(os.time())
pick(1)
