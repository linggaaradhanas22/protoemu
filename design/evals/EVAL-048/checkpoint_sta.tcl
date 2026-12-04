set corner $::env(CORNER)
define_corners $corner
read_liberty -corner $corner $::env(CELL_LIB)
read_liberty -corner $corner $::env(PAD_LIB)
read_db $::env(ODB)
set_cmd_units -time ns -capacitance pF -current mA -voltage V -resistance kOhm -distance um
set sta_report_default_digits 6
read_sdc $::env(SDC)
set clocks [all_clocks]
if {[llength $clocks] != 1 || abs([get_property $clocks period] - 16.667) > 0.000001 || ![get_property $clocks is_propagated]} {
    error "Expected the saved propagated 16.667 ns clock"
}
set_routing_layers -signal Metal2-Metal4
set layers {Metal2 Metal3 Metal4}
set_wire_rc -signal -layers $layers
set_wire_rc -clock -layers $layers
if {![grt::have_routes]} { error "No saved global routes; refusing the placement-only fallback" }
estimate_parasitics -global_routing
puts "Global-route parasitics estimated with RC layers: $layers"
report_parasitic_annotation > /reports/annotation.rpt
puts "Worst setup slack: [worst_slack -max -corner $corner] ns"
puts "Worst hold slack: [worst_slack -min -corner $corner] ns"
puts "Setup TNS: [total_negative_slack -max -corner $corner] ns"

set launch [get_cells $::env(LAUNCH)]
set capture [get_pins $::env(CAPTURE_PINS)]
if {[llength $launch] != 1 || [llength $capture] != [llength $::env(CAPTURE_PINS)]} {
    error "Could not resolve the mapped launch cell and capture pins"
}
puts "Target: $::env(LAUNCH) to [llength $capture] fetch D pins"
report_checks -corner $corner -path_delay max -sort_by_slack -group_path_count 10 \
    -format full_clock_expanded -fields {slew cap input net fanout} > /reports/overall.rpt
report_checks -corner $corner -path_delay max -sort_by_slack -group_path_count 3 \
    -format full_clock_expanded -fields {slew cap input net fanout} \
    -from $launch -to $capture > /reports/host-to-fetch.rpt
