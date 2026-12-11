

from quetion_paper.models import Branch
from quetion_paper.models import Pattern


def getAllBranches() :
    return Branch.objects.all()

def getAllPatterns():
    return Pattern.objects.all()

