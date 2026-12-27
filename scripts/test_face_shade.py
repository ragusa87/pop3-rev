import struct

from face_shade import QUAD, TRIANGLE, bucket_depth, darkening, queued_faces, queued_triangles, vertex_colours


def test_darkening_starts_12_cells_from_the_camera_and_grows_one_a_cell():
    assert [darkening(d) for d in (-6000, -3328, -3073, -3072, 0, 2048)] == [0, 0, 0, 1, 13, 21]


def test_vertex_colours():
    assert vertex_colours(28) == (224, 0)
    assert vertex_colours(42) == (255, 50)


def test_bucket_depth_inverts_the_sort_key():
    for depth in (-5000, 0, 4000):
        bucket = ((3 * depth + 0x15000) * 85 >> 8) // 16
        assert abs(bucket_depth(bucket) - depth) < 20


def test_queued_faces_follows_the_bucket_list_and_keeps_model_faces():
    def poly(kind, following, shade, thing):
        p = bytearray(0x46)
        p[0] = kind
        struct.pack_into("<I", p, 2, following)
        struct.pack_into("<I", p, 0x16, shade)
        struct.pack_into("<H", p, 0x42, thing)
        return bytes(p)

    polys = {100: poly(6, 200, 15, 7), 200: poly(1, 0, 9, 9)}
    assert list(queued_faces([0, 100], polys.get)) == [(1, 15, 7)]


def test_queued_triangles_finds_the_records():
    def record(kind, n, flags):
        r = bytearray(0x20 * (n + 1))
        struct.pack_into("<I", r, 0, kind)
        struct.pack_into("<I", r, 0xC, flags)
        struct.pack_into("<II", r, 0x30, 0xFFFFFFFF, 0x140E04)
        return bytes(r)

    got = list(queued_triangles(record(TRIANGLE, 3, 0x80) + record(QUAD, 4, 0) + bytes(0xA0)))
    assert [(f, len(c)) for f, c in got] == [(0x80, 3), (0, 4)]
    assert got[0][1][0] == (0xFFFFFFFF, 0x140E04)
