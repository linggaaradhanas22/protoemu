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
set stronger [$db findMaster sg13cmos5l_buf_4]
if {$stronger eq "NULL"} { error "Cannot find sg13cmos5l_buf_4" }

foreach name {fanout835 fanout662 _32331_ _32332_ fanout532 _32596_ fanout440} {
    set inst [$block findInst $name]
    if {$inst eq "NULL" || [[$inst getMaster] getName] ne "sg13cmos5l_buf_1"} {
        error "Unexpected source cell for $name"
    }
    set before [pin_nets $inst]
    if {![$inst swapMaster $stronger] || [[$inst getMaster] getName] ne "sg13cmos5l_buf_4"} {
        error "Could not upsize $name"
    }
    set after [pin_nets $inst]
    if {[lsort [dict keys $before]] ne [lsort [dict keys $after]]} { error "Pin set changed on $name" }
    dict for {pin net} $before {
        if {[dict get $after $pin] ne $net} { error "Connection changed on $name/$pin" }
    }
    puts "Upsized $name on [dict get $after X]"
}

detailed_placement -max_displacement {500 100}
check_placement -verbose
write_db $::env(TRIAL_DIR)/upsized.odb
