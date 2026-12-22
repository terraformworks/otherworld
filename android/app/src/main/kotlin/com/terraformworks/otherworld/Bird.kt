package com.terraformworks.otherworld

import android.content.Context
import android.graphics.BitmapFactory
import android.graphics.ImageDecoder
import android.graphics.drawable.AnimatedImageDrawable
import android.graphics.drawable.BitmapDrawable
import android.graphics.drawable.Drawable
import android.os.Build
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject

/** The bird's landing. It plays once when the app opens, then the bird stays on its wire while the words change. */
class Landing(context: Context) {
    // Where the feet grip, and how far the wire gives in each frame. Shares of the picture's width, written by tools/bird.py.
    private val about = JSONObject(context.assets.open("shared/landing.json").bufferedReader().use { it.readText() })
    private val each = about.getLong("each") * 1_000_000   // how long a drawing lasts
    val ratio = about.getDouble("ratio").toFloat()
    val gripX = about.getJSONArray("grip").getDouble(0).toFloat(); val gripY = about.getJSONArray("grip").getDouble(1).toFloat()
    private val give = about.getJSONArray("dip").let { d -> FloatArray(d.length()) { d.getDouble(it).toFloat() } }
    var bird by mutableStateOf<Drawable?>(null); private set
    var tick by mutableLongStateOf(0L); private set      // redraws the bird while it moves
    val dip get() = give[(tick / each).toInt().coerceIn(0, give.lastIndex)]

    suspend fun play(context: Context, still: Boolean) {
        val flight = if (still || Build.VERSION.SDK_INT < 28) null else withContext(Dispatchers.IO) { runCatching { ImageDecoder.decodeDrawable(ImageDecoder.createSource(context.assets, "shared/landing.webp")) as AnimatedImageDrawable }.getOrNull() }
        if (flight == null) { bird = withContext(Dispatchers.IO) { BitmapDrawable(context.resources, context.assets.open("shared/perched.webp").use { BitmapFactory.decodeStream(it) }) }; return }
        flight.repeatCount = 0; bird = flight; flight.start()
        val from = withFrameNanos { it }; while (tick < each * (give.size + 6)) withFrameNanos { tick = it - from }
    }
}

@Composable fun rememberLanding(still: Boolean): Landing {
    val context = LocalContext.current.applicationContext; val landing = remember { Landing(context) }
    LaunchedEffect(landing) { landing.play(context, still) }
    return landing
}

/** The wire, and the bird on it. It always faces the side with more room, and comes in from behind itself. */
@Composable fun Perch(landing: Landing, size: Dp, x: Dp, from: Dp) = Canvas(Modifier.fillMaxWidth().height(1.dp)) {
    val w = size.toPx(); val h = w * landing.ratio; val px = x.toPx(); val start = from.toPx(); val end = this.size.width; val y = .5f.dp.toPx(); val low = y + landing.dip * w
    drawPath(Path().apply {
        moveTo(start, y); cubicTo(start + (px - start) * .55f, y, px - (px - start) * .25f, low, px, low); cubicTo(px + (end - px) * .3f, low, px + (end - px) * .65f, y, end, y)
    }, Color(0x30122337), style = Stroke(1.dp.toPx()))
    val bird = landing.bird ?: return@Canvas; landing.tick
    withTransform({ if (px > end / 2) scale(-1f, 1f, Offset(px, y)); translate(px - w * landing.gripX, y - h * landing.gripY) }) {
        drawIntoCanvas { bird.setBounds(0, 0, w.toInt(), h.toInt()); bird.draw(it.nativeCanvas) }
    }
}
