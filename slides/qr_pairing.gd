extends Control

@onready var qr = $VBoxContainer/QRCodeRect

func _ready() -> void:
	var url = MPF.game.machine_vars.get("pair_url")
	if url != null:
		qr.data = url
		qr.visible = true
	else:
		qr.visible = false
		
	MPF.game.machine_update.connect(_on_machine_update)
	
func _on_machine_update(variable_name, value) -> void:
	if variable_name == "pair_url":
		if value != null:
			qr.data = value
			qr.visible = true
		else:
			qr.visible = false
