package com.terraformworks.otherworld

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.json.JSONArray
import org.json.JSONObject

data class Choice(val id: String, val title: String, val note: String?, val next: String)
data class Step(val title: String, val body: String?, val choices: List<Choice>, val foot: String?)

/** The steps and the words come from shared/flow.json, the same file every Otherworld app reads. */
class Flow(context: Context) {
    private val json = JSONObject(context.assets.open("shared/flow.json").bufferedReader().use { it.readText() })
    private val start = json.getString("start")
    val back: String = json.getString("back")
    val again: String = json.getString("again")
    private val steps = json.getJSONObject("steps").let { all ->
        all.keys().asSequence().associateWith { id ->
            val s = all.getJSONObject(id); val c = s.optJSONArray("choices") ?: JSONArray()
            Step(s.getString("title"), s.text("body"), (0 until c.length()).map { i -> c.getJSONObject(i).let { Choice(it.getString("id"), it.getString("title"), it.text("note"), it.getString("next")) } }, s.text("foot"))
        }
    }
    private fun JSONObject.text(k: String) = if (has(k)) getString(k) else null

    /** Follows the choices made so far. Stops at the first one that no longer exists, so an old answer can't strand anyone. */
    fun walk(path: List<String>): Pair<Step, List<String>> {
        var id = start; val good = mutableListOf<String>()
        for (choice in path) { val next = steps.getValue(id).choices.find { it.id == choice }?.next; if (next == null || next !in steps) break; id = next; good += choice }
        return steps.getValue(id) to good
    }
}

/** What this person chose, kept on this device. */
class Answers(context: Context, private val flow: Flow) {
    private val store = context.getSharedPreferences("answers", Context.MODE_PRIVATE)
    var path by mutableStateOf(flow.walk(store.getString("path", "")!!.split("/").filter { it.isNotEmpty() }).second)
        private set
    fun choose(id: String) = set(path + id)
    fun back() = set(path.dropLast(1))
    fun again() = set(emptyList())
    private fun set(p: List<String>) { path = flow.walk(p).second; store.edit().putString("path", path.joinToString("/")).apply() }
}
