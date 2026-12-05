local Cue = {}

function Cue.resolve(state, held, placing, tray, sockets, mat, components, help)
	if not state or state.firstOrder ~= "active" or not state.activeOrder then return end
	local board = state.activeBoard
	if not board then
		if placing then return "Нажмите на синий коврик", "Выберите место для платы внутри рамки.", mat end
		return nil
	end
	if board.boardId ~= state.activeOrder.boardId then return end
	local placed = 0
	for _, slot in ipairs(board.sockets or {}) do
		if slot.placedPart then
			if slot.polarityOk == false then return end
			placed += 1
		end
	end
	if placed > 0 and not help then return end
	for _, slot in ipairs(board.sockets or {}) do
		if slot.placedPart or (held and slot.componentId ~= held) then continue end
		local cfg = components[slot.componentId]
		local name = cfg and cfg.ShortName or slot.componentId
		if held and sockets[slot.id] then
			return "Установите " .. name, "Нажмите на гнездо «" .. (slot.label or slot.id) .. "» в рамке. Сверьте ориентацию детали с отметкой на плате.", sockets[slot.id]
		end
		for _, hit in ipairs(tray) do
			if hit:GetAttribute("ItemId") == slot.componentId then
				return "Возьмите " .. name, "Выберите деталь в рамке на лотке или нажмите её название в списке.", hit
			end
		end
	end
end

return Cue