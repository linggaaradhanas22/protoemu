# Run in KLayout with -b -r render-layout.rb and the three -rd variables below.
view = RBA::LayoutView.new
view.load_layout($gds, 0)
view.load_layer_props($layers)
view.set_config("background-color", "#10151c")
view.set_config("grid-visible", "false")
view.set_config("text-visible", "false")
# Show drawing metal only, and make the top routing layer easier to pick out.
metals = {
  "Metal1.drawing" => 0x22374D,
  "Metal2.drawing" => 0x316984,
  "Metal3.drawing" => 0x72AFCA,
  "Metal4.drawing" => 0x347D79,
  "TopMetal1.drawing" => 0xE4B35D
}
view.each_layer do |layer|
  color = metals[layer.name]
  layer.visible = !color.nil?
  if color
    layer.frame_color = color
    layer.fill_color = color
  end
end
view.max_hier
view.zoom_fit
view.save_image($output, 1600, 725)
