# Makefile
# See https://docs.cocotb.org/en/stable/quickstart.html for more info

# defaults
SIM ?= icarus
FST ?= -fst # Use more efficient FST format
TOPLEVEL_LANG ?= verilog
SRC_DIR = $(PWD)/../src
PROJECT_SOURCES = tt_um_linggaaradhanas22_protoemu.v
COCOTB_TEST_MODULES = test

ifeq ($(SIM),verilator)
COMPILE_ARGS += --timing -Wno-TIMESCALEMOD
endif

ifneq ($(GATES),yes)

# RTL simulation:
export PYTHONPATH := $(abspath ..):$(PYTHONPATH)
SIM_BUILD				= sim_build/rtl
PROJECT_SOURCES += cycle_timer.v program_store.v issue_core.v timed_drive.v timed_capture.v pad_adapter.v host_payload.v host_loader.v
VERILOG_SOURCES += $(addprefix $(SRC_DIR)/,$(PROJECT_SOURCES))
VERILOG_SOURCES += $(addprefix $(PWD)/,issue_core_tb.v timed_drive_tb.v timed_capture_tb.v pad_adapter_tb.v host_payload_tb.v host_loader_tb.v reset_fixture.v)
COCOTB_TEST_MODULES = test,test_integration,test_contention,test_system_pins,test_system_reset,test_system_uart,test_system_spi,test_system_i2c,test_system_flex,test_system_toolchain,test_system_host,test_system_ps2,test_system_timing,test_blocks,test_issue_core,test_timed_drive,test_timed_capture,test_pad_adapter,test_host_payload,test_host_loader

else

# Gate level simulation:
SIM_BUILD				= sim_build/gl
COMPILE_ARGS    += -DGL_TEST
COMPILE_ARGS    += -DFUNCTIONAL
COMPILE_ARGS    += -DSIM
# Cell models for the PDK in $(PDK) (ihp-sg13cmos5l or ihp-sg13g2), e.g. sg13cmos5l_stdcell.v
PDK ?= ihp-sg13cmos5l
PDK_CELL_PREFIX = $(patsubst ihp-%,%,$(PDK))
PDK_LIBS_REF = $(PDK_ROOT)/$(PDK)/libs.ref
VERILOG_SOURCES += $(PDK_LIBS_REF)/$(PDK_CELL_PREFIX)_io/verilog/$(PDK_CELL_PREFIX)_io.v
# Newer PDK versions ship the UDP (user-defined primitive) models in a separate file
VERILOG_SOURCES += $(wildcard $(PDK_LIBS_REF)/$(PDK_CELL_PREFIX)_stdcell/verilog/$(PDK_CELL_PREFIX)_udp.v)
VERILOG_SOURCES += $(PDK_LIBS_REF)/$(PDK_CELL_PREFIX)_stdcell/verilog/$(PDK_CELL_PREFIX)_stdcell.v

# this gets copied in by the GDS action workflow
VERILOG_SOURCES += $(PWD)/gate_level_netlist.v

endif

# Allow sharing configuration between design and testbench via `include`:
COMPILE_ARGS 		+= -I$(SRC_DIR)

# Include the testbench sources:
VERILOG_SOURCES += $(PWD)/tb.v
TOPLEVEL = tb

# include cocotb's make rules to take care of the simulator setup
include $(shell cocotb-config --makefiles)/Makefile.sim
