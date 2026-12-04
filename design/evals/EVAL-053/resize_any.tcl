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
if {[llength $swaps] == 0 || [llength $swaps] % 3} { error "Expected instance/old/new buffer triples" }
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

detailed_placement -max_displacement {500 100}
check_placement -verbose
write_db $::env(TRIAL_DIR)/upsized.odb
