set top tt_um_linggaaradhanas22_protoemu
set corner nom_slow_1p08V_125C
define_corners $corner
read_lef /pdk/libs.ref/sg13cmos5l_stdcell/lef/sg13cmos5l_tech.lef
read_lef /pdk/libs.ref/sg13cmos5l_stdcell/lef/sg13cmos5l_stdcell.lef
read_liberty -corner $corner [lindex [glob /pdk/libs.ref/sg13cmos5l_stdcell/lib/*_slow_1p08V_125C.lib] 0]
read_liberty -corner $corner [lindex [glob /pdk/libs.ref/sg13cmos5l_io/lib/*_slow_1p08V_3p0V_125C.lib] 0]
read_verilog /run/final/nl/$top.nl.v
link_design $top
read_sdc /run/final/sdc/$top.sdc
read_spef -corner $corner /run/final/spef/nom/$top.nom.spef

puts "Unfiltered setup slack (compare with LibreLane final metrics):"
report_worst_slack -max -digits 6

# Mapped flops for deadline_match[0:3] in this routed run, in slot order.
foreach cell {_57073_ _57071_ _57072_ _57074_} {
    puts "Setup into $cell/D:"
    report_checks -path_delay max -to [get_pins $cell/D] -format full -digits 6
    puts "Setup out of $cell:"
    report_checks -path_delay max -from [get_cells $cell] -format full -digits 6
}
