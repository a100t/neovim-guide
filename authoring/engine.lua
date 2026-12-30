-- Mechanics shared by the checked examples and the isolated practice buffer.
local M,api={},vim.api
function M.motion(keys)
  local raw=api.nvim_replace_termcodes(keys,true,true,true)
  api.nvim_feedkeys(raw,'nx',false)
end
function M.pos()
  return vim.fn.line('.')..':'..vim.fn.col('.')
end
function M.stage(c,win)
  local b=api.nvim_create_buf(false,true)
  api.nvim_buf_set_lines(b,0,-1,false,c.lines)
  vim.bo[b].bufhidden='wipe'
  if win and api.nvim_win_is_valid(win) then
    api.nvim_win_set_buf(win,b)
    api.nvim_set_current_win(win)
  else
    win=api.nvim_open_win(b,true,{relative='editor',row=1,col=1,width=c.width,height=c.height,
      style='minimal',border='none',noautocmd=true})
  end
  vim.wo[win].wrap=true
  vim.cmd('clearjumps')
  vim.fn.setcharsearch({char='',forward=1,['until']=0})
  vim.fn.setreg('/','')
  local row,col=c.origin:match('^(%d+):(%d+)$')
  api.nvim_win_set_cursor(win,{tonumber(row),tonumber(col)-1})
  vim.fn.winrestview({topline=1,lnum=tonumber(row),col=tonumber(col)-1,curswant=tonumber(col)-1,leftcol=0})
  assert(M.pos()==c.origin,'bad origin: '..M.pos()..' instead of '..c.origin)
  if c.mark then
    assert(api.nvim_buf_set_mark(b,c.mark[1],c.mark[2],c.mark[3]-1,{}))
  end
  vim.cmd('redraw')
  if c.pre~='' then M.motion(c.pre) end
  return win,b
end
function M.measure(c)
  local win,b=M.stage(c)
  local result={start=M.pos(),path={}}
  local tick=api.nvim_buf_get_changedtick(b)
  for _,key in ipairs(c.steps) do
    M.motion(key)
    table.insert(result.path,M.pos())
  end
  result.finish=M.pos()
  assert(api.nvim_buf_get_changedtick(b)==tick,'motion changed text')
  api.nvim_win_close(win,true)
  if #c.steps>1 then
    win,b=M.stage(c)
    M.motion(c.keys)
    assert(M.pos()==result.finish, 'combined command differs from steps')
    api.nvim_win_close(win,true)
  end
  if c.range then
    win,b=M.stage(c)
    vim.fn.setreg('z','')
    M.motion('"zy'..c.keys)
    result.yank=vim.fn.getreg('z')
    result.kind=vim.fn.getregtype('z')
    api.nvim_win_close(win,true)
  end
  return result
end
return M
