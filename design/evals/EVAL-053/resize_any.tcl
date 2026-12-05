proc pin_nets {inst} {
    set pins [dict create]
    foreach term [$inst getITerms] {
        set net [$term getNet]
        dict set pins [[$term getMTerm] getName] [expr {$net eq "NULL" ? "" : [$net getName]}]
    }
    return $pins
}

read_liberty $::env(CELL_LIB)
read_db $::env(SAVED_ODB)
set db [ord::get_db]
set block [[$db getChip] getBlock]
set swaps {}
if {[info exists ::env(BUFFER_SWAPS)]} {
    set file [open $::env(BUFFER_SWAPS)]
    set swaps [read $file]
    close $file
} else {
    foreach name {fanout835 fanout662 _32331_ _32332_ fanout532 _32596_ fanout440} {
        lappend swaps $name sg13cmos5l_buf_1 sg13cmos5l_buf_4
    }
}
if {[llength $swaps] % 3 ||
    ([llength $swaps] == 0 && ![info exists ::env(FANOUT_SPLITS)])} {
    error "Expected buffer swap triples unless running a split-only repair"
}
foreach {name old new} $swaps {
    set variant {^sg13cmos5l_(buf|nor4)_(1|2|4|8|16)$}
    if {![regexp $variant $old -> old_kind old_strength] ||
        ![regexp $variant $new -> new_kind new_strength] ||
        $old_kind ne $new_kind || $new_strength <= $old_strength} {
        error "Expected a stronger variant of the same buffer or nor4 function"
    }
    set stronger [$db findMaster $new]
    set inst [$block findInst $name]
    if {$stronger eq "NULL" || $inst eq "NULL" || [[$inst getMaster] getName] ne $old} {
        error "Unexpected source cell for $name"
    }
    set before [pin_nets $inst]
    if {![$inst swapMaster $stronger] || [[$inst getMaster] getName] ne $new} {
        error "Could not upsize $name"
    }
    set after [pin_nets $inst]
    if {[lsort [dict keys $before]] ne [lsort [dict keys $after]]} { error "Pin set changed on $name" }
    dict for {pin net} $before {
        if {[dict get $after $pin] ne $net} { error "Connection changed on $name/$pin" }
    }
    puts "Resized $name from $old to $new on [dict get $after [expr {[dict exists $after X] ? "X" : "Y"}]]"
}

if {[info exists ::env(SLEW_RELAY)] && $::env(SLEW_RELAY) ne ""} {
    lassign $::env(SLEW_RELAY) driver sink net_name
    set src [$block findInst $driver]
    set dst [$block findInst $sink]
    set net [$block findNet $net_name]
    if {$src eq "NULL" || $dst eq "NULL" || $net eq "NULL" ||
        [dict get [pin_nets $src] Y] ne $net_name ||
        [dict get [pin_nets $dst] A] ne $net_name ||
        [llength [$net getITerms]] != 2 || [llength [$net getBTerms]]} {
        error "Expected the reported NAND-to-buffer connection before antenna repair"
    }
    lassign [$src getLocation] x y
    set dbu [$block getDbUnitsPerMicron]
    set inserted [insert_buffer -load_pins [get_pins $sink/A] -buffer_cell sg13cmos5l_buf_4 \
        -location [list [expr {$x / double($dbu) + 10.0}] [expr {$y / double($dbu)}]] \
        -buffer_name eco_slew_relay -net_name eco_slew_relay_out]
    if {$inserted eq "NULL" || $inserted eq ""} { error "OpenROAD did not insert a relay" }
    set upstream [dict get [pin_nets $src] Y]
    set downstream [dict get [pin_nets $dst] A]
    if {$upstream eq "" || $downstream eq "" || $upstream eq $downstream ||
        [llength [[$block findNet $upstream] getITerms]] != 2 ||
        [llength [[$block findNet $downstream] getITerms]] != 2 ||
        [llength [[$block findNet $upstream] getBTerms]] ||
        [llength [[$block findNet $downstream] getBTerms]]} {
        error "Unexpected relay nets: $driver/Y=$upstream, $sink/A=$downstream"
    }
    # OpenROAD adds a unique suffix to -buffer_name. Read the relay from the new connection.
    foreach term [[$block findNet $upstream] getITerms] {
        if {[$term getInst] ne $src} { set relay [$term getInst] }
    }
    set relay_pins [pin_nets $relay]
    if {[[$relay getMaster] getName] ne "sg13cmos5l_buf_4" ||
        [dict get $relay_pins A] ne $upstream || [dict get $relay_pins X] ne $downstream} {
        error "Unexpected relay topology: $driver/Y=$upstream, relay=$relay_pins, $sink/A=$downstream"
    }
    puts "Inserted $driver/Y -> [$relay getName] -> $sink/A on $upstream and $downstream"
    global_connect
}

if {[info exists ::env(FANOUT_SPLITS)]} {
    source /split_fanout.tcl
    split_buffer_fanout $block $::env(FANOUT_SPLITS)
    global_connect
}

detailed_placement -max_displacement {500 100}
check_placement -verbose
write_db $::env(TRIAL_DIR)/upsized.odb
