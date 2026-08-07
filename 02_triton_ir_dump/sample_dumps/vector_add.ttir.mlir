module {
  tt.func public @add_kernel(%x: !tt.ptr<f32>, %y: !tt.ptr<f32>, %out: !tt.ptr<f32>, %n: i32) {
    %pid = tt.get_program_id x : i32
    %offs = tt.make_range {end = 1024 : i32, start = 0 : i32} : tensor<1024xi32>
    %mask = arith.cmpi slt, %offs, %n : tensor<1024xi1>
    %xv = tt.load %x, %mask : tensor<1024xf32>
    %yv = tt.load %y, %mask : tensor<1024xf32>
    %sum = arith.addf %xv, %yv : tensor<1024xf32>
    tt.store %out, %sum, %mask : tensor<1024xf32>
    tt.return
  }
}
