set corner $::env(CORNER)
define_corners $corner
foreach lib $::env(LIBS) { read_liberty -corner $corner $lib }
read_db $::env(ODB)
set_cmd_units -time ns -capacitance pF -current mA -voltage V -resistance kOhm -distance um
set sta_report_default_digits 6
read_sdc $::env(SDC)
set clocks [all_clocks]
if {[llength $clocks] != 1 || abs([get_property $clocks period] - 16.6666) > 0.000001 || ![get_property $clocks is_propagated]} {
    error "Expected the saved propagated 16.6666 ns clock"
}
read_spef -corner $corner $::env(SPEF)

proc measure {name} {
    global corner
    set metrics [list [worst_slack -max -corner $corner] \
        [total_negative_slack -max -corner $corner] [worst_slack -min -corner $corner]]
    puts [format {RESULT %s %.6f %.6f %.6f} $name {*}$metrics]
    flush stdout
    return $metrics
}

set db [ord::get_db]
set block [[$db getChip] getBlock]
set baseline [measure baseline]
report_parasitic_annotation

if {[info exists ::env(PLAN)]} {
    source $::env(PLAN)
    foreach variant $variants {
        lassign $variant name changes
        set undo {}
        foreach {inst_name old new} $changes {
            set inst [$block findInst $inst_name]
            set master [$db findMaster $new]
            if {$inst eq "NULL" || $master eq "NULL" || [[$inst getMaster] getName] ne $old} {
                error "Unexpected instance or master: $inst_name $old to $new"
            }
            lappend undo $inst [$inst getMaster]
            if {![$inst swapMaster $master]} { error "Could not swap $inst_name" }
        }
        measure $name
        report_checks -path_delay max -sort_by_slack -group_path_count 10 -format full_clock_expanded > /out/$name.rpt
        foreach {inst master} $undo {
            if {![$inst swapMaster $master]} { error "Could not restore [$inst getName]" }
        }
        foreach original $baseline restored [measure restored] {
            if {abs($original - $restored) > 0.000001} {
                error "Timing did not return to baseline after $name"
            }
        }
    }
}
