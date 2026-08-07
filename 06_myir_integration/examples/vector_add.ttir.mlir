module {
  tt.func public @vector_add(%x: !tt.ptr<f32>, %y: !tt.ptr<f32>, %out: !tt.ptr<f32>, %n: i32) {
    %pid = tt.get_program_id x : i32
    %c8 = arith.constant 8 : i32
    %base = arith.muli %pid, %c8 : i32
    %r = tt.make_range {end = 8 : i32, start = 0 : i32} : tensor<8xi32>
    %offs = arith.addi %base, %r : tensor<8xi32>
    %mask = arith.cmpi slt, %offs, %n : tensor<8xi1>
    %xp = tt.addptr %x, %offs : tensor<8x!tt.ptr<f32>>
    %yp = tt.addptr %y, %offs : tensor<8x!tt.ptr<f32>>
    %op = tt.addptr %out, %offs : tensor<8x!tt.ptr<f32>>
    %xv = tt.load %xp, %mask : tensor<8xf32>
    %yv = tt.load %yp, %mask : tensor<8xf32>
    %sum = arith.addf %xv, %yv : tensor<8xf32>
    tt.store %op, %sum, %mask : tensor<8xf32>
    tt.return
  }
}
