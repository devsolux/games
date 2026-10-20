## Base class for tests run by res://tests/support/run_tests.gd, the framework's
## bundled dependency-free Godot runner.
##
## `/test-setup` installs this file and `run_tests.gd` from
## `.claude/skills/test-setup/assets/godot/` into the game's `tests/support/`.
## Test files are named `*_test.gd`, extend this script by path
## (`extends "res://tests/support/test_case.gd"`) and define `test_*` methods,
## with optional `before_each()` / `after_each()`. A test fails when an
## assertion fails, a script error is logged while it runs, or it leaves orphan
## nodes behind.
extends RefCounted

## The running SceneTree, for tests that need nodes in the tree.
var tree: SceneTree

var _failures: PackedStringArray = []
var _owned: Array[Node] = []


## Records a failure unless `condition` is true.
func assert_true(condition: bool, message: String = "") -> void:
	if not condition:
		_fail("expected true", message)


## Records a failure unless `condition` is false.
func assert_false(condition: bool, message: String = "") -> void:
	if condition:
		_fail("expected false", message)


## Records a failure unless `actual == expected` (same type and value).
func assert_eq(actual: Variant, expected: Variant, message: String = "") -> void:
	if typeof(actual) != typeof(expected) or actual != expected:
		_fail("expected %s, got %s" % [var_to_str(expected), var_to_str(actual)], message)


## Records a failure unless two floats differ by at most `tolerance`.
func assert_almost_eq(actual: float, expected: float, tolerance: float = 0.0001, message: String = "") -> void:
	if absf(actual - expected) > tolerance:
		_fail("expected %s ± %s, got %s" % [expected, tolerance, actual], message)


## Adds `node` under the tree root and frees it after the test.
func add_to_tree(node: Node) -> Node:
	_owned.append(node)
	tree.root.add_child(node)
	return node


## Waits for `count` process frames.
func wait_frames(count: int = 1) -> void:
	for i in count:
		await tree.process_frame


## Waits for `count` physics frames.
func wait_physics_frames(count: int = 1) -> void:
	for i in count:
		await tree.physics_frame


func _fail(reason: String, message: String) -> void:
	_failures.append(reason if message.is_empty() else "%s: %s" % [message, reason])


func _release_owned() -> void:
	for node in _owned:
		if is_instance_valid(node):
			node.free()
	_owned.clear()
