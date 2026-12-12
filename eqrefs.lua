-- Referências cruzadas para as equações numeradas da apostila.
--
-- A numeração é a da apostila (\tag{5.234}), não a automática do Quarto. Este
-- filtro faz duas coisas:
--   1. dá um id (eqn-5-234) a cada equação em bloco que tem \tag{N.M};
--   2. transforma as menções "(5.234)" e "Eq. 5.234" do texto em links com a
--      classe "quarto-xref", que o Quarto usa para mostrar a equação ao passar
--      o mouse (hover preview). Menções a equações de outros capítulos apontam
--      para capN.html#eqn-N-M.
-- A lista de equações existentes vem de eqmap.lua (tools/gen_eqmap.py).

local ok, known = pcall(dofile, "eqmap.lua")
if not ok or type(known) ~= "table" then known = {} end

local own = {} -- ids de equações definidas neste documento

local function idof(a, b) return "eqn-" .. a .. "-" .. b end

-- Passo 1: ids nas equações
local function wrap_math(el)
  if el.mathtype ~= "DisplayMath" then return nil end
  local res = el
  local found = false
  local tags = {}
  for a, b in el.text:gmatch("\\tag{(%d+)%.(%d+)}") do tags[#tags + 1] = { a, b } end
  for i = #tags, 1, -1 do
    local id = idof(tags[i][1], tags[i][2])
    if not own[id] then
      own[id] = true
      res = pandoc.Span({ res }, pandoc.Attr(id))
      found = true
    end
  end
  if found then return res end
  return nil
end

-- Passo 2: links nas menções
local function make_link(a, b, label)
  local tag = a .. "." .. b
  local id = idof(a, b)
  local href
  if own[id] then
    href = "#" .. id
  elseif known[tag] then
    href = "cap" .. a .. ".html#" .. id
  else
    return nil
  end
  return pandoc.Link({ pandoc.Str(label) }, href, "", pandoc.Attr("", { "quarto-xref" }))
end

local function link_inlines(inls)
  local out = pandoc.Inlines({})
  local changed = false
  for i = 1, #inls do
    local el = inls[i]
    if el.t == "Str" then
      local text = el.text
      local handled = false

      -- "Eq. 5.234" / "Eqs. 5.234" (sem parênteses): Str, Space, Str "5.234"
      local a, b, rest = text:match("^(%d)%.(%d+)([%.,;:%)]*)$")
      if a and i >= 3 and inls[i - 1].t == "Space" and inls[i - 2].t == "Str"
          and inls[i - 2].text:match("Eqs?%.$") then
        local lk = make_link(a, b, a .. "." .. b)
        if lk then
          out:insert(lk)
          if rest ~= "" then out:insert(pandoc.Str(rest)) end
          changed = true
          handled = true
        end
      end

      -- "(5.234)" em qualquer posição do texto
      if not handled and text:find("%(%d%.%d+%)") then
        local pos = 1
        local pieces = {}
        local any = false
        while true do
          local s, e, ca, cb = text:find("%((%d)%.(%d+)%)", pos)
          if not s then break end
          local lk = make_link(ca, cb, text:sub(s, e))
          if lk then
            if s > pos then pieces[#pieces + 1] = pandoc.Str(text:sub(pos, s - 1)) end
            pieces[#pieces + 1] = lk
            pos = e + 1
            any = true
          else
            -- não é uma equação conhecida: segue procurando depois deste trecho
            if s > pos then pieces[#pieces + 1] = pandoc.Str(text:sub(pos, s - 1)) end
            pieces[#pieces + 1] = pandoc.Str(text:sub(s, e))
            pos = e + 1
          end
        end
        if any then
          if pos <= #text then pieces[#pieces + 1] = pandoc.Str(text:sub(pos)) end
          for _, p in ipairs(pieces) do out:insert(p) end
          changed = true
          handled = true
        end
      end

      if not handled then out:insert(el) end
    else
      out:insert(el)
    end
  end
  if changed then return out end
  return nil
end

return {
  { Math = wrap_math },
  {
    traverse = "topdown",
    Header = function(h) return h, false end, -- não aninhar links em títulos
    Link = function(l) return l, false end,   -- nem dentro de outros links
    Inlines = link_inlines,
  },
}
