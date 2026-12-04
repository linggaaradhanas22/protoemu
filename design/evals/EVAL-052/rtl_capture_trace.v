`timescale 1ns/1ps

module rtl_capture_trace;
    initial begin
        #641000;
        $dumpfile("capture-rtl.vcd");
        $dumpvars(2, tb.user_project.capture);
        #1730;
        $dumpoff;
    end
endmodule
