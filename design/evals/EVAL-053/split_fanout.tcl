proc split_buffer_fanout {block manifest} {
    set file [open $manifest r]
    set rows [read $file]
    close $file
    if {[llength $rows] == 0 || [llength $rows] % 4} { error "Expected driver/input/output/load-count rows" }
    foreach {name input output count} $rows {
        set inst [$block findInst $name]
        set in_net [$block findNet $input]
        set out_net [$block findNet $output]
        set clone_name eco_fanout_$name
        if {$inst eq "NULL" || $in_net eq "NULL" || $out_net eq "NULL" ||
            [$block findInst $clone_name] ne "NULL" || [$block findNet ${clone_name}_out] ne "NULL"} {
            error "Missing checkpoint topology or duplicate split for $name"
        }
        set master [$inst getMaster]
        set a [$inst findITerm A]
        set x [$inst findITerm X]
        if {![regexp {^sg13cmos5l_buf_(1|2|4|8|16)$} [$master getName]] ||
            [$a getNet] ne $in_net || [$x getNet] ne $out_net ||
            [$out_net getSigType] ne "SIGNAL" || [llength [$out_net getBTerms]] ||
            [llength [$out_net getITerms]] != $count + 1 || $count < 2 || $count > 8} {
            error "Unexpected buffer topology at $name ($input -> $output)"
        }
        set loads {}
        foreach term [$out_net getITerms] {
            if {$term eq $x} { continue }
            set sink [$term getInst]
            if {![$term isInputSignal] || [string match sg13cmos5l_antenna* [[$sink getMaster] getName]]} {
                error "Expected a pre-antenna signal load on $output"
            }
            lassign [$sink getLocation] sx sy
            lappend loads [list $sx $sy "[$sink getName]/[[$term getMTerm] getName]" $term]
        }
        set input_loads 0
        foreach term [$in_net getITerms] { if {[$term isInputSignal]} { incr input_loads } }
        foreach term [$in_net getBTerms] { if {[$term getIoType] ne "INPUT"} { incr input_loads } }
        if {$input_loads >= 8} { error "No fanout headroom on $input for $clone_name" }

        set by_x [lsort -integer -index 0 [lsort -index 2 $loads]]
        set by_y [lsort -integer -index 1 [lsort -index 2 $loads]]
        set dx [expr {[lindex $by_x end 0] - [lindex $by_x 0 0]}]
        set dy [expr {[lindex $by_y end 1] - [lindex $by_y 0 1]}]
        set ordered [expr {$dx >= $dy ? $by_x : $by_y}]
        set moved [lrange $ordered [expr {$count / 2}] end]
        set clone [odb::dbInst_create $block $master $clone_name]
        set branch [odb::dbNet_create $block ${clone_name}_out]
        set clone_a [$clone findITerm A]
        set clone_x [$clone findITerm X]
        $clone_a connect $in_net
        $clone_x connect $branch
        lassign [$inst getLocation] ix iy
        $clone setOrient [$inst getOrient]
        $clone setLocation [expr {$ix + [$master getWidth]}] $iy
        $clone setPlacementStatus PLACED
        foreach row $moved {
            set term [lindex $row 3]
            $term disconnect
            $term connect $branch
            if {[$term getNet] ne $branch} { error "Could not move [lindex $row 2] from $output" }
        }
        set kept [expr {[llength [$out_net getITerms]] - 1}]
        set split [expr {[llength [$branch getITerms]] - 1}]
        if {$kept + $split != $count || max($kept, $split) > 4 ||
            [$x getNet] ne $out_net || [$clone_a getNet] ne $in_net || [$clone_x getNet] ne $branch} {
            error "Incomplete fanout split on $output"
        }
        puts "Split $name/$clone_name on $input: $count loads -> $kept + $split"
    }
}
