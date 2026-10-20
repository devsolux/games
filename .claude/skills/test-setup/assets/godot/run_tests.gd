## Dependency-free GDScript test runner, the framework's default Godot test path.
##
## `/test-setup` installs this file and `test_case.gd` from
## `.claude/skills/test-setup/assets/godot/` into the game's `tests/support/`.
## It needs no download; gdUnit4 is an optional upgrade the owner must approve.
## Run headless from the project root:
##
##   godot --headless --path . --script res://tests/support/run_tests.gd
##
## Discovers res://tests/unit and res://tests/integration `*_test.gd` files in
## sorted order, runs each `test_*` method on a fresh instance, and writes JUnit
## XML to res://reports/junit.xml. A test fails on a failed assertion, a script
## error logged while it runs, or leaked orphan nodes; a test file that cannot
## load or does not extend test_case.gd is recorded as a failure. Exit 0 only
## when at least one test ran and none failed; 1 on any failure/error; 2 when
## no tests were found.
extends SceneTree

const ROOTS: PackedStringArray = ["res://tests/unit", "res://tests/integration"]
const REPORT := "res://reports/junit.xml"
const BASE := "res://tests/support/test_case.gd"


class ErrorCapture extends Logger:
	var errors: PackedStringArray = []

	func _log_error(function: String, file: String, line: int, code: String, rationale: String,
			_editor_notify: bool, _error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		var text := code if rationale.is_empty() else "%s (%s)" % [rationale, code]
		errors.append("%s at %s:%d in %s()" % [text, file, line, function])

	func _log_message(_message: String, _error: bool) -> void:
		pass


var _capture := ErrorCapture.new()


func _initialize() -> void:
	OS.add_logger(_capture)
	_run.call_deferred()


func _run() -> void:
	var suites: Array[Dictionary] = []
	var total := 0
	var failed := 0
	for path in _discover():
		var suite := await _run_file(path)
		suites.append(suite)
		total += suite.cases.size()
		failed += suite.failures
	OS.remove_logger(_capture)
	_write_report(suites, total, failed)
	print("TESTS: %d executed, %d failed, report %s" % [total, failed, REPORT])
	quit(2 if total == 0 else (1 if failed > 0 else 0))


func _discover() -> PackedStringArray:
	var found: PackedStringArray = []
	for root_path in ROOTS:
		_collect(root_path, found)
	found.sort()
	return found


func _collect(dir_path: String, found: PackedStringArray) -> void:
	var dir := DirAccess.open(dir_path)
	if dir == null:
		return
	for name in dir.get_directories():
		_collect(dir_path.path_join(name), found)
	for name in dir.get_files():
		if name.ends_with("_test.gd"):
			found.append(dir_path.path_join(name))


func _run_file(path: String) -> Dictionary:
	var suite := {"name": path, "cases": [], "failures": 0, "time": 0.0}
	_capture.errors.clear()
	var script := load(path) as GDScript
	if script == null or not script.can_instantiate():
		_add_case(suite, "load", 0.0, ["cannot load test script"] + Array(_capture.errors))
		return suite
	if not _extends_base(script):
		# Without the base class the runner cannot run it; never skip it silently.
		_add_case(suite, "load", 0.0, ['does not extend "%s"' % BASE])
		return suite
	for method in script.get_script_method_list():
		var name: String = method.name
		if name.begins_with("test_"):
			await _run_case(script, name, suite)
	return suite


func _extends_base(script: Script) -> bool:
	while script != null:
		if script.resource_path == BASE:
			return true
		script = script.get_base_script()
	return false


func _run_case(script: GDScript, method: String, suite: Dictionary) -> void:
	await process_frame
	var orphans_before := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	_capture.errors.clear()
	var started := Time.get_ticks_usec()
	var test = script.new()
	test.tree = self
	if test.has_method("before_each"):
		await test.before_each()
	await test.call(method)
	if test.has_method("after_each"):
		await test.after_each()
	test._release_owned()
	var problems: Array = Array(test._failures) + Array(_capture.errors)
	test = null
	await process_frame
	var leaked := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) - orphans_before
	if leaked > 0:
		problems.append("left %d orphan node(s)" % int(leaked))
	_add_case(suite, method, (Time.get_ticks_usec() - started) / 1000000.0, problems)


func _add_case(suite: Dictionary, name: String, seconds: float, problems: Array) -> void:
	suite.cases.append({"name": name, "time": seconds, "problems": problems})
	suite.time += seconds
	if not problems.is_empty():
		suite.failures += 1
		printerr("FAIL %s::%s\n  %s" % [suite.name, name, "\n  ".join(problems)])


func _write_report(suites: Array[Dictionary], total: int, failed: int) -> void:
	var project := str(ProjectSettings.get_setting("application/config/name", "tests"))
	var lines: PackedStringArray = ['<?xml version="1.0" encoding="UTF-8"?>',
		'<testsuites name="%s" tests="%d" failures="%d" errors="0" skipped="0">' % [_xml(project), total, failed]]
	for suite in suites:
		lines.append('  <testsuite name="%s" tests="%d" failures="%d" errors="0" skipped="0" time="%.6f">'
			% [_xml(suite.name), suite.cases.size(), suite.failures, suite.time])
		var classname := _xml(suite.name.trim_prefix("res://").trim_suffix(".gd").replace("/", "."))
		for case in suite.cases:
			lines.append('    <testcase classname="%s" name="%s" time="%.6f">' % [classname, _xml(case.name), case.time])
			if not case.problems.is_empty():
				var detail := "\n".join(case.problems)
				lines.append('      <failure message="%s">%s</failure>' % [_xml(case.problems[0]), _xml(detail)])
			lines.append("    </testcase>")
		lines.append("  </testsuite>")
	lines.append("</testsuites>")
	DirAccess.make_dir_recursive_absolute(REPORT.get_base_dir())
	var file := FileAccess.open(REPORT, FileAccess.WRITE)
	file.store_string("\n".join(lines) + "\n")
	file.close()


func _xml(text: String) -> String:
	return text.xml_escape(true)
