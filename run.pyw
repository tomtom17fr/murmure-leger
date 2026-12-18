"""Lancement.

  pythonw run.pyw            -> lance l'application (icône près de l'horloge)
  pythonw run.pyw --settings -> ouvre la fenêtre Réglages
"""

import sys

if "--settings" in sys.argv:
    from murmure_leger.settings_gui import main
else:
    from murmure_leger.app import main
main()
