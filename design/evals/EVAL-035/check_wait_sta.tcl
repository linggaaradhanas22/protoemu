set top tt_um_linggaaradhanas22_protoemu
set corner nom_slow_1p08V_125C
define_corners $corner
read_lef /pdk/libs.ref/sg13cmos5l_stdcell/lef/sg13cmos5l_tech.lef
read_lef /pdk/libs.ref/sg13cmos5l_stdcell/lef/sg13cmos5l_stdcell.lef
read_liberty -corner $corner [lindex [glob /pdk/libs.ref/sg13cmos5l_stdcell/lib/*_slow_1p08V_125C.lib] 0]
read_liberty -corner $corner [lindex [glob /pdk/libs.ref/sg13cmos5l_io/lib/*_slow_1p08V_3p0V_125C.lib] 0]
read_verilog /run/52-openroad-fillinsertion/$top.nl.v
link_design $top
read_sdc /run/52-openroad-fillinsertion/$top.sdc
read_spef -corner $corner /run/54-openroad-rcx/nom/$top.nom.spef
report_worst_slack -max -digits 6

foreach cell {_60063_ _60064_ _60065_ _60066_} {
    puts "Setup into $cell/D:"
    report_checks -path_delay max -to [get_pins $cell/D] -format summary -digits 6
    puts "Setup out of $cell/Q:"
    report_checks -path_delay max -from [get_cells $cell] -format summary -digits 6
}
