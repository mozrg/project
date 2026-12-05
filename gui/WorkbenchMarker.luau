local Marker={}
function Marker.new(parent)
	local frame=Instance.new("Frame")
	frame.Name="TutorialTarget"
	frame.BackgroundTransparency=1
	frame.Visible=false
	frame.ZIndex=16
	frame.Parent=parent
	for _,x in {0,1} do
		for _,y in {0,1} do
			for _,size in {Vector2.new(7,2),Vector2.new(2,7)} do
				local bar=Instance.new("Frame")
				bar.AnchorPoint=Vector2.new(x,y)
				bar.Position=UDim2.fromScale(x,y)
				bar.Size=UDim2.fromOffset(size.X,size.Y)
				bar.BorderSizePixel=1
				bar.BorderColor3=Color3.fromRGB(42,39,26)
				bar.BackgroundColor3=Color3.fromRGB(255,224,130)
				bar.ZIndex=16
				bar.Parent=frame
			end
		end
	end
	return frame
end
function Marker.draw(frame, part, camera)
	if not part or not part.Parent then frame.Visible=false; return end
	local center,visible=camera:WorldToScreenPoint(part.Position)
	if not visible then frame.Visible=false; return end
	local dx,dy=0,0
	for _,x in {-0.5,0.5} do
		for _,y in {-0.5,0.5} do
			for _,z in {-0.5,0.5} do
				local p=camera:WorldToScreenPoint(part.CFrame * (part.Size * Vector3.new(x,y,z)))
				dx=math.max(dx,math.abs(p.X-center.X))
				dy=math.max(dy,math.abs(p.Y-center.Y))
			end
		end
	end
	dx=math.max(10,math.ceil(dx)+3)
	dy=math.max(10,math.ceil(dy)+3)
	frame.Position=UDim2.fromOffset(math.round(center.X)-dx,math.round(center.Y)-dy)
	frame.Size=UDim2.fromOffset(2*dx,2*dy)
	frame.Visible=true
end
return Marker