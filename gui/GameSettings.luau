local Lighting = game:GetService("Lighting")

local GameSettings = {}

local values = {
	sfxVolume = 1.0,
	ambientVolume = 1.0,
	zoomSensitivity = 1.0,
	postFx = true,
	showHints = true,
}

local listeners = {}

function GameSettings.Get(key: string): any
	return values[key]
end

function GameSettings.GetAll()
	return table.clone(values)
end

function GameSettings.ApplyPostFx()
	local enabled = values.postFx == true
	for _, d in ipairs(Lighting:GetChildren()) do
		if d:IsA("BloomEffect") or d:IsA("DepthOfFieldEffect") or d:IsA("ColorCorrectionEffect") then
			d.Enabled = enabled
		end
	end
end

function GameSettings.Set(key: string, val: any)
	if values[key] == val then
		return
	end
	values[key] = val
	if key == "postFx" then
		GameSettings.ApplyPostFx()
	end
	for _, cb in ipairs(listeners) do
		task.spawn(cb, key, val)
	end
end

function GameSettings.OnChanged(cb: (string, any) -> ()): () -> ()
	table.insert(listeners, cb)
	return function()
		local idx = table.find(listeners, cb)
		if idx then
			table.remove(listeners, idx)
		end
	end
end

return GameSettings
