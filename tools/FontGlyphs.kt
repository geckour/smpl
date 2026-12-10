import java.awt.Color
import java.awt.Font
import java.awt.RenderingHints
import java.awt.font.FontRenderContext
import java.awt.image.BufferedImage
import java.io.File
import java.util.stream.Collectors
import kotlin.math.roundToInt

// Writes the centre lines of the given characters of one font (Skeleton.kt; the way the app Plabo makes the data of its glowing stroke
// text), for building a font file from them (tools/build_font.py).
// Arguments: the font file, a UTF-8 file with the characters (line breaks are skipped), the tolerance (how far a simplified line may
// stray, in percent of the em), the file to write, optionally a file of tolerances for single characters (lines of
// "<character><tab><tolerance>", with "<tab>hollow" to hollow out its filled parts first (see hollowed); lines starting with # are
// skipped; "-" for none), and optionally the tolerance for marks: small
// lines that share no point with the other lines of the character (a tilde, a breve, a ring, a hook above), which lose their shape
// at the usual tolerance (a tilde turns into a slanted stroke and reads as an acute).
// With --rings=<tolerance>, a ring (a closed line) that simplifying leaves with less than RING_KEPT of its area is simplified again
// at that tolerance (the small flat circles of Hangul, such as the ㅇ under ㅗ, turn into flat triangles and lozenges).
// With --hollow-open=<px>, only the parts thicker than that opening are hollowed (default HOLLOW_OPEN), and with --rings-hollowed,
// --rings applies only to the rings around the hollowed parts, also when they hang at one junction (the balls of Gujarati).
// Each line of the output: the code point in hex, a tab, then "advance|polyline;polyline;…" in DATA_UNITS per em (a polyline being
// "x,y x,y …" with a leading @ when it is closed; the origin is the left end of the baseline, y upwards).
// With --glyphs, the second file lists glyphs by number instead (lines of "<glyph number><tab><name><tab><code point of the
// character it stands for, in hex>": the vertical forms, which have no code point), and each line of the output starts with the name;
// the tolerances of the character it stands for apply.
// The characters are worked on in parallel, each thread with its own copy of the font.

fun main(args: Array<String>) {
    val base = Font.createFont(Font.TRUETYPE_FONT, File(args[0]))
    val fonts = ThreadLocal.withInitial { base.deriveFont(RASTER_EM.toFloat()) }
    // what to draw: (label of the output line, the character it stands for, the glyph number or null to draw the character itself)
    val byGlyph = "--glyphs" in args
    val items = if (byGlyph) File(args[1]).readLines().filter { it.isNotBlank() }.map { line ->
        val (gid, name, code) = line.split('\t'); Triple(name, code.trim().toInt(16), gid.toInt())
    } else File(args[1]).readText().codePoints().toArray().filter { it != '\n'.code && it != '\r'.code }.distinct().sorted()
        .map { Triple("%04X".format(it), it, null as Int?) }
    val tolerance = args[2].toFloat()
    val out = File(args[3])
    // after the four arguments: the overrides file and the mark tolerance, and the flags --rethin and --rings=<tolerance> anywhere
    // (see where they are used)
    val optional = args.drop(4).filter { !it.startsWith("--") }
    val rethin = "--rethin" in args
    val ringTolerance = args.firstOrNull { it.startsWith("--rings=") }?.substringAfter("=")?.toFloat()
    // --hollow-open=<px>: how thick a part must be to be hollowed (the radius of the opening; default HOLLOW_OPEN). Gujarati (12-10):
    // 15 hollows the balls at the ends and joints of its strokes (36-44 px) and leaves the nukta dots (about 28 px)
    // --rings-hollowed: draw again (--rings) only the rings around the parts that hollowing takes out, and also such loops that hang at one junction
    // (a line that starts and ends at the same point: the ring of a ball at the end of a stroke). Gujarati (12-10): the rings of its
    // balls are small and fold into a line at 6 %, and the other rings of the glyphs that share their characters stay as they are
    val ringsHollowed = "--rings-hollowed" in args
    val hollowOpen = args.firstOrNull { it.startsWith("--hollow-open=") }?.substringAfter("=")?.toInt() ?: HOLLOW_OPEN
    // lines of the overrides: "<character><tab><tolerance>[<tab>hollow]"; "hollow" hollows out the filled parts (see hollowed)
    val rows = if (optional.isNotEmpty() && optional[0] != "-") File(optional[0]).readLines().filter { it.isNotBlank() && !it.startsWith("#") }
        .map { line -> line.split('\t') } else emptyList()
    val overrides = rows.associate { it[0].codePointAt(0) to it[1].trim().toFloat() }
    val hollow = rows.filter { row -> row.drop(2).any { it.trim() == "hollow" } }.map { it[0].codePointAt(0) }.toSet()
    val markTolerance = optional.getOrNull(1)?.toFloat()
    val context = FontRenderContext(null, false, true)
    val retried = java.util.concurrent.ConcurrentLinkedQueue<String>()
    val dotted = java.util.concurrent.ConcurrentLinkedQueue<String>()
    val redrawn = java.util.concurrent.ConcurrentLinkedQueue<String>()

    fun encode(item: Triple<String, Int, Int?>): String? {
        val (label, codePoint, glyph) = item
        val font = fonts.get()
        if (glyph == null && !font.canDisplay(codePoint)) return null
        val limit = overrides[codePoint] ?: tolerance
        val glyphs = if (glyph != null) font.createGlyphVector(context, intArrayOf(glyph))
            else font.createGlyphVector(context, String(Character.toChars(codePoint)))
        val advance = (glyphs.getGlyphMetrics(0).advanceX / RASTER_EM * DATA_UNITS).roundToInt()
        val shape = glyphs.getGlyphOutline(0)
        val box = shape.bounds
        if (box.isEmpty) return "%s\t%d|".format(label, advance)
        val pad = 4
        val image = BufferedImage(box.width + 2 * pad, box.height + 2 * pad, BufferedImage.TYPE_BYTE_GRAY)
        val g = image.createGraphics()
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_OFF)
        g.color = Color.WHITE; g.translate(pad - box.x, pad - box.y); g.fill(shape); g.dispose()
        val rendered = Array(image.height) { y -> BooleanArray(image.width) { x -> image.raster.getSample(x, y, 0) > 127 } }
        // the parts that hollowing takes out (with --rings-hollowed, only the rings around them are drawn again)
        val inner = if (codePoint in hollow) hollowInner(rendered, hollowOpen) else null
        val filled = if (inner != null) Array(rendered.size) { y -> BooleanArray(rendered[0].size) { x -> rendered[y][x] && !inner[y][x] } } else rendered
        val holes = inner?.let { m -> m.indices.flatMap { y -> m[y].indices.filter { x -> m[y][x] }.map { x -> (x + 0.5f) to (y + 0.5f) } } } ?: emptyList()
        var skeleton = thinned(filled)
        // The thinning (Zhang–Suen) can wipe out a stroke that becomes a diagonal two pixels thick (⸌ kept 14 of 3,967 pixels; × of
        // Noto Sans JP lost 72 %) and cuts the ends of some diagonal strokes short (く, 辶). With --rethin, when much of the shape is left
        // far from the lines, thin it again grown by a pixel to the right (which changes how thick such a diagonal becomes), and keep
        // that when it clearly leaves less behind. The lines move by half a pixel at most.
        val left = if (rethin) lost(filled, skeleton) else 0
        if (left > LOST_MIN) {
            val grown = Array(filled.size) { y -> BooleanArray(filled[0].size) { x -> filled[y][x] || (x > 0 && filled[y][x - 1]) } }
            val other = thinned(grown)
            val leftOther = lost(filled, other)
            if (leftOther * 2 < left && left - leftOther > LOST_MIN) {
                skeleton = other
                retried += label
            }
        }
        // The thinning can also wipe out a round dot whole (which one goes depends on where it falls on the pixels: a dot of ※ and of ：,
        // two of the three of ⅷ). A piece of the shape that keeps no pixel of the lines gets a dot at its middle, drawn like the others.
        val vanished = vanishedPieces(filled, skeleton)
        if (vanished.isNotEmpty()) dotted += label
        val parts = ArrayList<String>()
        val traces = tracesOf(skeleton, SPUR * RASTER_EM, DOT * RASTER_EM) + vanished.map { dotAt(it, DOT * RASTER_EM) }
        for ((index, trace) in traces.withIndex()) {
            val own = if (markTolerance != null && !trace.dot && isMark(traces, index)) minOf(limit, markTolerance) else limit
            val rings = ringTolerance != null && (!ringsHollowed || holes.any { inside(trace.points, it) })
            val kept = when {
                trace.dot -> trace.points
                ringsHollowed && rings && trace.points.size > 3 && kotlin.math.abs(trace.points.first().first - trace.points.last().first) +
                    kotlin.math.abs(trace.points.first().second - trace.points.last().second) <= 4 -> {  // ends within 4 px: a loop at a junction
                    val line = thin(trace.points, own / 100f * RASTER_EM)
                    val whole = area(trace.points)
                    if (own > ringTolerance!! && whole > 0f && area(line) < RING_KEPT * whole) {
                        val again = thin(trace.points, ringTolerance / 100f * RASTER_EM)
                        if (again != line) redrawn += label
                        again
                    } else line
                }
                trace.closed -> {
                    val ring = thinClosed(trace.points, own / 100f * RASTER_EM)
                    // A ring that keeps few points loses much of its area: a lozenge keeps 64 % of an ellipse, a triangle about 40 %,
                    // most pentagons 70-76 % (the share depends on the number of points, not on how flat the ellipse is). Below
                    // RING_KEPT, draw it again at the ring tolerance; most pentagons and the rounder rings stay as they are.
                    val whole = area(trace.points)
                    if (rings && own > ringTolerance!! && whole > 0f && area(ring) < RING_KEPT * whole) {
                        val again = thinClosed(trace.points, ringTolerance / 100f * RASTER_EM)
                        if (again != ring) redrawn += label
                        again
                    } else ring
                }
                else -> thin(trace.points, own / 100f * RASTER_EM)
            }
            val points = kept.map { ((it.first + box.x - pad) / RASTER_EM * DATA_UNITS).roundToInt() to (-(it.second + box.y - pad) / RASTER_EM * DATA_UNITS).roundToInt() }
                .fold(ArrayList<Pair<Int, Int>>()) { list, p -> if (list.lastOrNull() != p) list += p; list }
            val closed = trace.closed && points.size >= 3
            val ring = if (closed && points.first() == points.last()) points.dropLast(1) else points
            if (ring.size < 2) continue
            parts += (if (closed) "@" else "") + ring.joinToString(" ") { "${it.first},${it.second}" }
        }
        return "%s\t%d|%s".format(label, advance, parts.joinToString(";"))
    }

    val started = System.currentTimeMillis()
    if (markTolerance != null) println("marks (lines under $MARK_SIZE em that touch no other line) at $markTolerance%")
    if (ringTolerance != null) println("rings that simplifying leaves with less than $RING_KEPT of their area at $ringTolerance%")
    val results = items.parallelStream().map { encode(it) ?: "" }.collect(Collectors.toList())
    val lines = results.filter { it.isNotEmpty() }
    val missing = items.zip(results).filter { it.second.isEmpty() }.map { it.first.first }
    out.writeText(lines.joinToString("\n", postfix = "\n"))
    println("wrote $out: ${lines.size} ${if (byGlyph) "glyphs" else "characters"} in ${(System.currentTimeMillis() - started) / 1000} s" +
        (if (overrides.isEmpty()) "" else ", ${overrides.size} with their own tolerance") +
        (if (hollow.isEmpty()) "" else ", ${hollow.size} hollowed") +
        (if (retried.isEmpty()) "" else ", thinned again (grown) ${retried.size}: ${retried.sorted().joinToString(" ")}") +
        (if (dotted.isEmpty()) "" else ", dots for pieces the thinning wiped out ${dotted.size}: ${dotted.sorted().joinToString(" ")}") +
        (if (redrawn.isEmpty()) "" else ", rings drawn again ${redrawn.size} in ${redrawn.toSet().size} characters") +
        if (missing.isEmpty()) "" else ", missing ${missing.size} (${missing.take(10).joinToString(" ")}…)")
}

/** Farther than this from the thinned lines (px), a pixel of the shape counts as left behind: a Thin stroke is about 12 px wide */
const val LOST_RADIUS = 10

/** How many pixels may be left behind before the thinning is tried again (a Thin stroke 0.05 em long is about 280 px) */
const val LOST_MIN = 200

/** How many pixels of the filled shape lie farther than [LOST_RADIUS] from the skeleton (a 3-4 chamfer distance, in thirds of a px) */
fun lost(filled: Array<BooleanArray>, skeleton: Array<BooleanArray>): Int {
    val h = filled.size; val w = filled[0].size; val far = Int.MAX_VALUE / 2
    val d = Array(h) { y -> IntArray(w) { x -> if (skeleton[y][x]) 0 else far } }
    for (y in 0 until h) for (x in 0 until w) {
        var v = d[y][x]
        if (x > 0) v = minOf(v, d[y][x - 1] + 3)
        if (y > 0) {
            v = minOf(v, d[y - 1][x] + 3)
            if (x > 0) v = minOf(v, d[y - 1][x - 1] + 4)
            if (x < w - 1) v = minOf(v, d[y - 1][x + 1] + 4)
        }
        d[y][x] = v
    }
    for (y in h - 1 downTo 0) for (x in w - 1 downTo 0) {
        var v = d[y][x]
        if (x < w - 1) v = minOf(v, d[y][x + 1] + 3)
        if (y < h - 1) {
            v = minOf(v, d[y + 1][x] + 3)
            if (x < w - 1) v = minOf(v, d[y + 1][x + 1] + 4)
            if (x > 0) v = minOf(v, d[y + 1][x - 1] + 4)
        }
        d[y][x] = v
    }
    return (0 until h).sumOf { y -> (0 until w).count { x -> filled[y][x] && d[y][x] > LOST_RADIUS * 3 } }
}

/**
 * The middles (px, like the points of a [Trace]) of the pieces of the filled shape (8-connected) that keep no pixel of the skeleton.
 * A skeleton thinned from the shape grown a pixel to the right may run a pixel to the right of a piece, which counts as kept (it cannot
 * belong to another piece: that pixel would join the two).
 */
fun vanishedPieces(filled: Array<BooleanArray>, skeleton: Array<BooleanArray>): List<P> {
    val h = filled.size; val w = filled[0].size
    val seen = Array(h) { BooleanArray(w) }
    val middles = ArrayList<P>()
    for (y in 0 until h) for (x in 0 until w) if (filled[y][x] && !seen[y][x]) {
        val stack = ArrayDeque(listOf(x to y)); seen[y][x] = true
        var sx = 0f; var sy = 0f; var count = 0; var kept = false
        while (stack.isNotEmpty()) {
            val (cx, cy) = stack.removeLast(); sx += cx + 0.5f; sy += cy + 0.5f; count++
            if (skeleton[cy][cx] || (cx + 1 < w && skeleton[cy][cx + 1])) kept = true
            for (dy in -1..1) for (dx in -1..1) {
                val qx = cx + dx; val qy = cy + dy
                if (qx in 0 until w && qy in 0 until h && filled[qy][qx] && !seen[qy][qx]) { seen[qy][qx] = true; stack += qx to qy }
            }
        }
        if (!kept) middles += sx / count to sy / count
    }
    return middles
}

/** Thicker than this (px) counts as a filled part when hollowing: the strokes of the Thin weight are about 12 px wide */
const val HOLLOW_OPEN = 10

/** How wide a ring is left along the outline of a filled part (px): about the width of a Thin stroke */
const val HOLLOW_RING = 12

private fun disk(r: Int) = (-r..r).flatMap { dy -> (-r..r).filter { dx -> dx * dx + dy * dy <= r * r }.map { dx -> dx to dy } }

private fun erode(a: Array<BooleanArray>, r: Int): Array<BooleanArray> {
    val h = a.size; val w = a[0].size; val d = disk(r)
    return Array(h) { y -> BooleanArray(w) { x -> d.all { (dx, dy) -> val qx = x + dx; val qy = y + dy; qx in 0 until w && qy in 0 until h && a[qy][qx] } } }
}

private fun dilate(a: Array<BooleanArray>, r: Int): Array<BooleanArray> {
    val h = a.size; val w = a[0].size; val d = disk(r)
    return Array(h) { y -> BooleanArray(w) { x -> d.any { (dx, dy) -> val qx = x + dx; val qy = y + dy; qx in 0 until w && qy in 0 until h && a[qy][qx] } } }
}

/**
 * The shape with its filled parts (what survives an opening of [HOLLOW_OPEN] px) hollowed out, leaving a ring [HOLLOW_RING] px wide
 * along their outline, so that the thinning draws a line around them (the head of ᴥ) and the usual centre lines elsewhere.
 */
fun hollowed(filled: Array<BooleanArray>, open: Int = HOLLOW_OPEN): Array<BooleanArray> {
    val inner = hollowInner(filled, open)
    return Array(filled.size) { y -> BooleanArray(filled[0].size) { x -> filled[y][x] && !inner[y][x] } }
}

/** The parts that [hollowed] takes out: what survives an opening of [open] px, shrunk by [HOLLOW_RING] px */
fun hollowInner(filled: Array<BooleanArray>, open: Int = HOLLOW_OPEN): Array<BooleanArray> =
    erode(dilate(erode(filled, open), open), HOLLOW_RING)

/** Whether [p] is inside the polygon of [points] (closed back to the first point; even-odd) */
fun inside(points: List<P>, p: P): Boolean {
    var inside = false
    for (i in points.indices) {
        val a = points[i]; val b = points[(i + 1) % points.size]
        if ((a.second > p.second) != (b.second > p.second) &&
            p.first < (b.first - a.first) * (p.second - a.second) / (b.second - a.second) + a.first) inside = !inside
    }
    return inside
}

/** How large a mark may be: the longer side of its box, in ems (a tilde is about 0.3 em wide; the strokes of letters are longer) */
const val MARK_SIZE = 0.35f

/**
 * Whether a line is a mark: smaller than [MARK_SIZE] and sharing no point with the other lines (lines that meet at a junction share
 * the junction's point, so the short pieces of a letter, such as the arches of an m, are not marks).
 */
fun isMark(traces: List<Trace>, index: Int): Boolean {
    val points = traces[index].points
    val width = points.maxOf { it.first } - points.minOf { it.first }
    val height = points.maxOf { it.second } - points.minOf { it.second }
    if (maxOf(width, height) >= MARK_SIZE * RASTER_EM) return false
    val own = points.toHashSet()
    return traces.indices.none { it != index && traces[it].points.any { p -> p in own } }
}

/** Below this share of its area (after simplifying / before), a ring is simplified again at the ring tolerance (see --rings) */
const val RING_KEPT = 0.7f

/** The area inside a closed polyline (px²; the shoelace formula, sign dropped) */
fun area(points: List<P>): Float {
    var sum = 0.0
    for (i in points.indices) {
        val a = points[i]; val b = points[(i + 1) % points.size]
        sum += a.first.toDouble() * b.second - b.first.toDouble() * a.second
    }
    return (kotlin.math.abs(sum) / 2).toFloat()
}
