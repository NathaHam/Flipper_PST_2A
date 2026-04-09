extends Label

var increasing := false  # indique si on augmente l'opacité
var alpha := 1.0         # valeur actuelle de l'opacité
var speed := 10.0         # vitesse du clignotement

func _process(delta):
    # change alpha
    if increasing:
        alpha += speed * delta
        if alpha >= 1.0:
            alpha = 1.0
            increasing = false
    else:
        alpha -= speed * delta
        if alpha <= 0.2:   # on garde un minimum pour qu'il reste visible
            alpha = 0.2
            increasing = true

    # applique alpha
    modulate.a = alpha
