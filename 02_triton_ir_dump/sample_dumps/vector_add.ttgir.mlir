module attributes {"ttg.num-warps" = 4 : i32} {
  #blocked = #ttg.blocked<{sizePerThread = [1], threadsPerWarp = [32], warpsPerCTA = [4], order = [0]}>
  tt.func public @add_kernel(%x: !tt.ptr<f32>, %y: !tt.ptr<f32>, %out: !tt.ptr<f32>, %n: i32) {
    %offs = tt.make_range {end = 1024 : i32, start = 0 : i32} : tensor<1024xi32, #blocked>
    %mask = arith.cmpi slt, %offs, %n : tensor<1024xi1, #blocked>
    %xv = tt.load %x, %mask : tensor<1024xf32, #blocked>
    %yv = tt.load %y, %mask : tensor<1024xf32, #blocked>
    %sum = arith.addf %xv, %yv : tensor<1024xf32, #blocked>
    tt.store %out, %sum, %mask : tensor<1024xf32, #blocked>
    tt.return
  }
}
