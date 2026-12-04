source /input.tcl
foreach {glob libs} $::env(CELL_LIBS) {
    if {[string match $glob $::env(DEFAULT_CORNER)]} {
        foreach lib $libs { read_liberty $lib }
    }
}
read_db /input.odb
read_sdc /input.sdc
set_wire_rc -clock -layers {Metal2 Metal3 Metal4}
set_wire_rc -signal -layers {Metal2 Metal3 Metal4}
estimate_parasitics -placement
repair_clock_inverters
set args [list -buf_list $::env(CTS_CLK_BUFFERS) -root_buf $::env(CTS_ROOT_BUFFER) \
    -sink_clustering_enable -apply_ndr $::env(CTS_APPLY_NDR)]
set size $::env(SCREEN_SIZE)
if {$size ne "auto"} { lappend args -sink_clustering_size $size }
clock_tree_synthesis {*}$args

set block [[[ord::get_db] getChip] getBlock]
set leaves 0
set branches 0
set leaf_over 0
set branch_over 0
set max_leaf 0
set max_branch 0
foreach net [$block getNets] {
    set name [$net getName]
    if {$name ne $::env(CLOCK_NET) && [$net getSigType] ne "CLOCK" && ![string match clknet_* $name]} {
        continue
    }
    set loads 0
    foreach term [$net getITerms] {
        if {![$term isOutputSignal]} { incr loads }
    }
    if {[string match clknet_leaf_* $name]} {
        incr leaves
        if {$loads > 8} { incr leaf_over }
        set max_leaf [expr {max($max_leaf, $loads)}]
    } else {
        incr branches
        if {$loads > 8} { incr branch_over }
        set max_branch [expr {max($max_branch, $loads)}]
    }
}
if {$leaves == 0 || $branches == 0} { error "No clock tree in the screening database" }
puts "RESULT $size leaves=$leaves leaf_over=$leaf_over max_leaf=$max_leaf branches=$branches branch_over=$branch_over max_branch=$max_branch"
