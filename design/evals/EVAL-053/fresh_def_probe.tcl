if {$::env(PHASE) eq "import"} {
    set f [open lefs.txt r]
    foreach lef [split [string trim [read $f]] \n] { read_lef $lef }
    close $f
    read_def fixed.def
    set block [ord::get_db_block]
    set target [$block findNet net253]
    set fixed 0
    set unfixed {}
    set other 0
    foreach net [$block getNets] {
        set wire [$net getWire]
        if {$wire eq "NULL" || $net eq $target} { continue }
        set decoder [odb::new_dbWireDecoder]
        $decoder begin $wire
        $decoder next
        set kind [$decoder getWireType]
        odb::delete_dbWireDecoder $decoder
        if {$kind eq "FIXED"} {
            incr fixed
        } else {
            incr other
            if {[llength $unfixed] < 10} { lappend unfixed "[$net getName]:$kind" }
        }
    }
    puts "Fresh DEF wire types: $fixed fixed, $other not fixed ($unfixed)"
    write_def imported.def
    if {$fixed == 0 || $other != 0 || $target eq "NULL" || [$target getWire] eq "NULL"} {
        error "Fresh import did not preserve the expected fixed paths"
    }
    write_db imported.odb
} elseif {$::env(PHASE) eq "guides"} {
    read_db imported.odb
    read_guides archive.guide
    write_guides imported.guide
    write_db guided.odb
} elseif {$::env(PHASE) eq "route"} {
    read_db guided.odb
    set net [[ord::get_db_block] findNet net253]
    odb::dbWire_destroy [$net getWire]
    detailed_route -droute_end_iter 12 -or_seed 42 -output_drc route.drc
    if {[$net getWire] eq "NULL"} { error "Target wire was not restored" }
    if {[detailed_route_num_drvs] != 0} { error "Detailed routing found violations" }
    check_antennas -report_file antenna.rpt
    write_def routed.def
} else {
    error "Expected import, guides or route phase"
}
