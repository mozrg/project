local SoundService = game:GetService("SoundService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local SoundsFolder = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Assets"):WaitForChild("Sounds")
local GameSettings = require(script.Parent:WaitForChild("GameSettings"))

local SoundFX = {}

function SoundFX.Play(name: string, pitch: number?, volume: number?, emitter: BasePart?)
	local master = tonumber(GameSettings.Get("sfxVolume")) or 1.0
	if master <= 0.001 then
		return
	end
	local template = SoundsFolder:FindFirstChild(name)
	if not template or not template:IsA("Sound") then
		return
	end

	local s = template:Clone()
	if pitch then
		s.PlaybackSpeed = pitch
	end
	s.Volume = (volume or s.Volume) * master
	if emitter then
		s.RollOffMode = Enum.RollOffMode.InverseTapered
		s.RollOffMinDistance = 2.5
		s.RollOffMaxDistance = 9
	end
	s.Parent = emitter or SoundService

	local ok = pcall(function()
		s:Play()
	end)
	if not ok then
		s:Destroy()
		return
	end

	local cleaned = false
	local function cleanup()
		if not cleaned then
			cleaned = true
			if s and s.Parent then
				s:Destroy()
			end
		end
	end

	s.Ended:Connect(cleanup)
	task.delay(4, cleanup)
end

function SoundFX.Click(pitch: number?)
	SoundFX.Play("ClickSound", pitch or 1.0, 0.16)
end

function SoundFX.Beep(good: boolean?, volume: number?)
	if good == false then
		SoundFX.Play("ErrorSound", 1, volume or 0.20)
	else
		SoundFX.Play("BeepSound", 1, volume or 0.20)
	end
end

function SoundFX.Cash()
	SoundFX.Play("CashSound", 1.0, 0.22)
end

function SoundFX.Spark(emitter: BasePart?)
	SoundFX.Play("SparkSound", 1.0, 0.12, emitter)
end

function SoundFX.Flux()
	SoundFX.Play("ClickSound", 1.45, 0.12)
end

function SoundFX.Screw()
	SoundFX.Play("ClickSound", 0.78, 0.18)
end

function SoundFX.Relay()
	SoundFX.Play("ClickSound", 0.58, 0.20)
end

function SoundFX.FlashTick()
	SoundFX.Play("ClickSound", 1.75, 0.08)
end

function SoundFX.FlashDone()
	SoundFX.Play("BeepSound", 1.25, 0.22)
end

function SoundFX.ThermalToggle(on: boolean)
	SoundFX.Play("BeepSound", if on then 1.32 else 0.78, 0.16)
end

return SoundFX
