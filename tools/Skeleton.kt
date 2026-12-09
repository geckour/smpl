import kotlin.math.hypot

// The centre lines of glyphs: a filled glyph is thinned down to lines one pixel wide (Zhang–Suen), the lines are followed into
// polylines, pruned of the short spurs thinning leaves, and simplified (Douglas–Peucker). Used by FontGlyphs.kt.
// Copied on 2026-12-09 from the studies of the glowing stroke text of the app Plabo (its local-tools/text-study: the simplification
// from TextMock.kt, the thinning and the tracing from TextSkeleton.kt, DATA_UNITS from GlyphData.kt), leaving out what draws with the
// app's code. Changed on 2026-12-09, in the tracing only (tracesOf; the app's line data is made with the code as it was): where the
// thinning leaves a line two pixels thick, a line that runs into the pixels another line has taken is joined to that line instead of
// ending just short of it (the gap in the top edge of ▩, the open bottom of the 口 of 鑾); a line does not stop at the node it left
// for its first four pixels, not two (the loop of ㆠ stopped as a tiny ring right at its node and was then followed in short pieces);
// and the short pieces a ring without a node breaks into are dropped (the ticks on Ơ and ｇ).

typealias P = Pair<Float, Float>

fun distance(a: P, b: P) = hypot(a.first - b.first, a.second - b.second)

/** Distance from [p] to the segment [a]–[b] */
fun offLine(p: P, a: P, b: P): Float {
    val dx = b.first - a.first; val dy = b.second - a.second
    val len2 = dx * dx + dy * dy
    if (len2 == 0f) return distance(p, a)
    val t = (((p.first - a.first) * dx + (p.second - a.second) * dy) / len2).coerceIn(0f, 1f)
    return distance(p, a.first + t * dx to a.second + t * dy)
}

/** Douglas–Peucker: the fewest points of an open polyline that stay within [tolerance] of it */
fun thin(points: List<P>, tolerance: Float): List<P> {
    if (points.size < 3) return points
    var worst = 0f; var at = 0
    for (i in 1 until points.size - 1) { val d = offLine(points[i], points.first(), points.last()); if (d > worst) { worst = d; at = i } }
    if (worst <= tolerance) return listOf(points.first(), points.last())
    return thin(points.subList(0, at + 1), tolerance).dropLast(1) + thin(points.subList(at, points.size), tolerance)
}

/** The same for a closed outline (the result does not repeat its first point) */
fun thinClosed(outline: List<P>, tolerance: Float): List<P> {
    val points = if (outline.size > 1 && outline.first() == outline.last()) outline.dropLast(1) else outline
    if (points.size < 4) return points
    val far = points.indices.maxByOrNull { distance(points[0], points[it]) }!!
    return thin(points.subList(0, far + 1), tolerance).dropLast(1) + thin(points.subList(far, points.size) + points[0], tolerance).dropLast(1)
}

/** How many px an em is when a glyph is filled for thinning */
const val RASTER_EM = 480

/** Spurs shorter than this are taken to be left by thinning, not part of the character (in ems) */
const val SPUR = 0.03f

/** How large a dot (a full stop, the dot of an i) is drawn: the distance from its centre to its corners, in ems */
const val DOT = 0.016f

/** One centre line: points in px (y grows downwards) and whether it closes on itself. A [dot] is a small diamond, not to be simplified */
class Trace(val points: List<P>, val closed: Boolean, val dot: Boolean = false)

/** What thins down to a point is drawn as a small diamond, so that it can be seen */
fun dotAt(centre: P, radius: Float) = Trace(
    listOf(centre.first to centre.second - radius, centre.first + radius to centre.second, centre.first to centre.second + radius, centre.first - radius to centre.second),
    closed = true, dot = true,
)

/** The eight neighbours, the four that share a side first */
val AROUND = listOf(0 to -1, 1 to 0, 0 to 1, -1 to 0, 1 to -1, 1 to 1, -1 to 1, -1 to -1)

/** The same neighbours in the order they lie around a pixel */
val RING = listOf(0 to -1, 1 to -1, 1 to 0, 1 to 1, 0 to 1, -1 to 1, -1 to 0, -1 to -1)

/** Zhang–Suen thinning: peels a filled shape until lines one pixel wide are left */
fun thinned(filled: Array<BooleanArray>): Array<BooleanArray> {
    val h = filled.size; val w = filled[0].size
    val a = Array(h) { filled[it].copyOf() }
    var changed = true
    while (changed) {
        changed = false
        for (pass in 0..1) {
            val drop = ArrayList<Int>()
            for (y in 1 until h - 1) for (x in 1 until w - 1) {
                if (!a[y][x]) continue
                val r = BooleanArray(8) { a[y + RING[it].second][x + RING[it].first] } // N NE E SE S SW W NW
                val n = r.count { it }
                if (n < 2 || n > 6) continue
                if ((0 until 8).count { !r[it] && r[(it + 1) % 8] } != 1) continue
                val keep = if (pass == 0) (r[0] && r[2] && r[4]) || (r[2] && r[4] && r[6]) else (r[0] && r[2] && r[6]) || (r[0] && r[4] && r[6])
                if (!keep) drop += y * w + x
            }
            for (i in drop) a[i / w][i % w] = false
            if (drop.isNotEmpty()) changed = true
        }
    }
    return a
}

fun lengthOf(points: List<P>): Float = (1 until points.size).sumOf { distance(points[it - 1], points[it]).toDouble() }.toFloat()

/**
 * Follows the lines of a thinned shape. Ends and junctions are the nodes; what runs between two nodes is an edge. Short edges that
 * end freely at a junction are dropped as spurs, and edges that meet two at a time are joined into longer lines.
 * @param spur the longest spur to drop, in px
 */
fun tracesOf(skeleton: Array<BooleanArray>, spur: Float, dot: Float): List<Trace> {
    val h = skeleton.size; val w = skeleton[0].size
    fun on(x: Int, y: Int) = x in 0 until w && y in 0 until h && skeleton[y][x]
    // how many separate runs of neighbours lie around the pixel: 1 at an end, 2 along a line, 3 or more at a junction
    fun runs(x: Int, y: Int) = (0 until 8).count { !on(x + RING[it].first, y + RING[it].second) && on(x + RING[(it + 1) % 8].first, y + RING[(it + 1) % 8].second) }
    val node = Array(h) { y -> BooleanArray(w) { x -> on(x, y) && runs(x, y) != 2 } }
    // node pixels that touch form one node
    val cluster = Array(h) { IntArray(w) { -1 } }
    val centres = ArrayList<P>()
    for (y in 0 until h) for (x in 0 until w) if (node[y][x] && cluster[y][x] < 0) {
        val id = centres.size; val stack = ArrayDeque(listOf(x to y)); cluster[y][x] = id
        var sx = 0f; var sy = 0f; var count = 0
        while (stack.isNotEmpty()) {
            val (px, py) = stack.removeLast(); sx += px + 0.5f; sy += py + 0.5f; count++
            for ((dx, dy) in AROUND) { val qx = px + dx; val qy = py + dy; if (on(qx, qy) && node[qy][qx] && cluster[qy][qx] < 0) { cluster[qy][qx] = id; stack += qx to qy } }
        }
        centres += sx / count to sy / count
    }
    class Edge(var points: List<P>, var a: Int, var b: Int)
    val edges = ArrayList<Edge>()
    val visited = Array(h) { BooleanArray(w) }
    val owner = Array(h) { IntArray(w) { -1 } }  // which edge (its index) took the pixel
    fun centre(x: Int, y: Int): P = x + 0.5f to y + 0.5f
    for (y in 0 until h) for (x in 0 until w) if (node[y][x]) {
        val start = cluster[y][x]
        for ((dx, dy) in AROUND) {
            var cx = x + dx; var cy = y + dy
            if (!on(cx, cy) || node[cy][cx] || visited[cy][cx]) continue
            val points = arrayListOf(centres[start], centre(cx, cy)); visited[cy][cx] = true; owner[cy][cx] = edges.size
            var px = x; var py = y; var end = -1; var steps = 1
            while (true) {
                // a node next to this pixel ends the edge (but not the node the edge has only just left: not within its first four pixels)
                val stop = AROUND.map { cx + it.first to cy + it.second }.firstOrNull { (qx, qy) -> on(qx, qy) && node[qy][qx] && !(qx == px && qy == py) && !(steps <= 4 && cluster[qy][qx] == start) }
                if (stop != null) { end = cluster[stop.second][stop.first]; points += centres[end]; break }
                val next = AROUND.map { cx + it.first to cy + it.second }.firstOrNull { (qx, qy) -> on(qx, qy) && !node[qy][qx] && !visited[qy][qx] } ?: break
                px = cx; py = cy; cx = next.first; cy = next.second; visited[cy][cx] = true; owner[cy][cx] = edges.size; points += centre(cx, cy); steps++
            }
            // Stuck on pixels another edge has taken (where the thinning left the line two pixels thick): end at a node within two pixels,
            // or else split the edge that took the neighbouring pixel there, making a node, and end at it
            if (end < 0) {
                var best = -1; var bestD = Int.MAX_VALUE
                for (dy in -2..2) for (dx in -2..2) {
                    val qx = cx + dx; val qy = cy + dy
                    if (on(qx, qy) && node[qy][qx] && !(steps <= 4 && cluster[qy][qx] == start) && dx * dx + dy * dy < bestD) { bestD = dx * dx + dy * dy; best = cluster[qy][qx] }
                }
                if (best >= 0) { end = best; points += centres[end] }
                else {
                    val me = edges.size
                    val contact = AROUND.map { cx + it.first to cy + it.second }.firstOrNull { (qx, qy) -> on(qx, qy) && !(qx == px && qy == py) && owner[qy][qx] >= 0 && owner[qy][qx] != me }
                    if (contact != null) {
                        val (qx, qy) = contact; val j = owner[qy][qx]; val other = edges[j]
                        val at = other.points.indexOf(centre(qx, qy))
                        if (at > 0 && at < other.points.size - 1) {
                            val id = centres.size; centres += centre(qx, qy)
                            val first = Edge(other.points.subList(0, at + 1).toList(), other.a, id)
                            val second = Edge(other.points.subList(at, other.points.size).toList(), id, other.b)
                            edges[j] = first; edges += second
                            for (p in second.points.drop(1)) { val ox = (p.first - 0.5f).toInt(); val oy = (p.second - 0.5f).toInt(); if (ox in 0 until w && oy in 0 until h && owner[oy][ox] == j) owner[oy][ox] = edges.size - 1 }
                            end = id; points += centres[id]
                            // this edge goes in after the second half of the split one, one index later
                            for (p in points) { val ox = (p.first - 0.5f).toInt(); val oy = (p.second - 0.5f).toInt(); if (ox in 0 until w && oy in 0 until h && owner[oy][ox] == me) owner[oy][ox] = me + 1 }
                        }
                    }
                }
            }
            edges += Edge(points, start, end)
        }
    }
    // rings without a node
    val rings = ArrayList<Trace>()
    for (y in 0 until h) for (x in 0 until w) if (on(x, y) && !node[y][x] && !visited[y][x]) {
        val points = arrayListOf(centre(x, y)); visited[y][x] = true
        var cx = x; var cy = y
        while (true) {
            val next = AROUND.map { cx + it.first to cy + it.second }.firstOrNull { (qx, qy) -> on(qx, qy) && !node[qy][qx] && !visited[qy][qx] } ?: break
            cx = next.first; cy = next.second; visited[cy][cx] = true; points += centre(cx, cy)
        }
        // a piece of a ring that got stuck before closing, shorter than a spur, is dropped (what thinning left beside the line)
        val f = points.first(); val l = points.last()
        if ((kotlin.math.abs(f.first - l.first) > 1.5f || kotlin.math.abs(f.second - l.second) > 1.5f) && lengthOf(points) < spur) continue
        rings += Trace(points, true)
    }
    fun degree(id: Int) = edges.sumOf { (if (it.a == id) 1 else 0) + (if (it.b == id) 1 else 0) }
    // what thinned down to a point: nodes that no line leaves (found now, before spurs are dropped and lines are joined)
    val dots = centres.indices.filter { degree(it) == 0 }.map { dotAt(centres[it], dot) }
    // spurs: short edges with one free end, at a junction of three or more
    repeat(3) {
        val drop = edges.filter { e -> e.a >= 0 && e.b >= 0 && e.a != e.b && lengthOf(e.points) < spur && ((degree(e.a) == 1 && degree(e.b) >= 3) || (degree(e.b) == 1 && degree(e.a) >= 3)) }
        // of several spurs at one junction, only the shortest goes at a time
        val perJunction = drop.groupBy { if (degree(it.a) == 1) it.b else it.a }.map { (_, group) -> group.minByOrNull { lengthOf(it.points) }!! }
        edges.removeAll(perJunction)
    }
    // join the edges that meet two at a time
    var joined = true
    while (joined) {
        joined = false
        for (id in centres.indices) {
            val at = edges.filter { it.a == id || it.b == id }
            if (degree(id) != 2 || at.size != 2) continue
            val (first, second) = at
            val head = if (first.b == id) first.points else first.points.reversed()
            val tail = if (second.a == id) second.points else second.points.reversed()
            val merged = Edge(head + tail.drop(1), if (first.b == id) first.a else first.b, if (second.a == id) second.b else second.a)
            edges.remove(first); edges.remove(second); edges += merged; joined = true
        }
    }
    return edges.map { e ->
        when {
            e.a == e.b && e.a >= 0 -> Trace(e.points.dropLast(1), true)
            // a line that stands alone and is shorter than a dot is wide is a dot too
            e.a >= 0 && e.b >= 0 && degree(e.a) == 1 && degree(e.b) == 1 && lengthOf(e.points) < dot * 2 ->
                dotAt((e.points.first().first + e.points.last().first) / 2f to (e.points.first().second + e.points.last().second) / 2f, dot)
            else -> Trace(e.points, false)
        }
    } + rings + dots
}

/** How many units an em is divided into in the data */
const val DATA_UNITS = 200
