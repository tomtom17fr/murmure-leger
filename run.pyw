"""Lancement.

  pythonw run.pyw            -> lance l'application (icône près de l'horloge)
  pythonw run.pyw --settings -> ouvre la fenêtre Réglages
  autres options             -> commandes sans fenêtre (murmure_leger/commands.py)
"""

import sys

if "--settings" in sys.argv:
    from murmure_leger.settings_gui import main
elif len(sys.argv) > 1:
    from murmure_leger.commands import main
else:
    from murmure_leger.app import main
main()
