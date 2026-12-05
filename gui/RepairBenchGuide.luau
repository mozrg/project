local Guide = {}

function Guide.step(board, inventory, heldUid)
	if board.tested and board.quality ~= "Poor" then
		return "Тест пройден", "Сдайте устройство заказчику.", nil, nil, 5
	end
	local checked, measured, changed = 0, 0, false
	for _,socket in board.sockets do
		local part = socket.placedPart
		local name = socket.label or socket.id
		if not part then
			for _,spare in inventory do
				if spare.itemId == socket.componentId and not spare.isRock and (not spare.inspected or spare.defect=="None") then
					if heldUid==spare.uid then return name, "Нажмите на гнездо и совместите метки полярности.", "Hands", socket.id, 3 end
					return name, "Выберите запасную деталь в лотке.", "Hands", spare.uid, 3, socket
				end
			end
			return name, "Откройте магазин на ПК и купите замену для этой детали.", "Shop", nil, 3, socket
		end
		if part.inspected then checked+=1 end
		if part.inspected and (part.defect=="Full" or part.defect=="Partial" or part.defect=="Short" or part.defect=="Rock") then
			for _,pad in board.pads do
				if pad.socketId==socket.id and pad.state~="Empty" and pad.state~="Lifted" then
					return "Под замену · "..name, name.." вне нормы ("..tostring(part.readout).."). Снимите припой с выводов детали оплёткой [5].", "Braid", pad.id, 3
				end
			end
			return name, "Припой снят. Снимите деталь «"..name.."» инструментом [1] Руки.", "Hands", socket.id, 3
		end
		if part.source~="Client" then changed=true end
	end
	for _,pad in board.pads do
		if pad.measuredState then measured+=1 end
		if pad.state=="Lifted" then
			return "Оторван пятак · "..pad.label,"Восстановите дорожку медной перемычкой [5 Оплётка] (-$4), затем пропаяйте.", "Braid", pad.id, 3
		elseif pad.state=="Empty" or (pad.measuredState and pad.state~="Clean") then
			if pad.state=="Burnt" or pad.state=="Bridged" then
				return "Дефект пайки · "..pad.label,"Очистите соединение оплёткой [5], затем запаяйте его.", "Braid", pad.id, 3
			end
			return "Восстановите пайку","Запаяйте контакт "..pad.label.." паяльником.", "Iron", pad.id, 3
		end
		if pad.measuredState and pad.measuredState~="Clean" and pad.state=="Clean" then changed=true end
	end
	if changed then return "Контроль ремонта","Нажмите «7 Тест ЛБП», чтобы проверить устройство.", "Test", nil, 4 end
	if checked<#board.sockets then
		for _,socket in board.sockets do
			if not socket.placedPart.inspected then
				return "Проверьте "..(socket.label or socket.id), "Выберите мультиметр и режим «Авто». Нажмите на корпус указанной детали.", "Meter", socket.id, 2
			end
		end
	end
	for _,pad in board.pads do
		if not pad.measuredState then return "Прозвоните контакт "..pad.label,"Мультиметром в режиме «Авто» нажмите на круглую контактную площадку.", "Meter", pad.id, 2 end
	end
	return "Замеры завершены","Нажмите «7 Тест ЛБП», чтобы проверить устройство.", "Test", nil, 4
end

return Guide