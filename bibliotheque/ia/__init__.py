"""La petite bibliothèque d'IA des leçons « Ingénierie d'IA ».

Tout tourne sur ton ordinateur, sans internet et sans compte :
  Tokeniseur          découpe un texte en tokens (un vrai BPE, entraîné sur les textes de l'appli)
  vecteur, mots_connus des embeddings de démonstration, sur 8 dimensions de sens
  ModeleMots          un tout petit modèle de langue : les scores du mot suivant
  LLM                 un modèle de langage simulé (ou un vrai, si tu mets ta clé d'API dans .env)
  decouper, lire_procedures, BaseVectorielle   pour le RAG
  outil, executer_sql, schema_base, BaseLivraisons   pour les agents
  ErreurService       ce que lève un appel qui échoue (LLM(pannes=0.3))
"""
from .tokens import Tokeniseur
from .vecteurs import vecteur, mots_connus, DIMENSIONS
from .mots import ModeleMots
from .llm import LLM, Reponse, ErreurService
from .rag import decouper, lire_procedures, BaseVectorielle
from .agent import outil, executer_sql, schema_base, BaseLivraisons

__all__ = ["Tokeniseur", "vecteur", "mots_connus", "DIMENSIONS", "ModeleMots", "LLM", "Reponse", "ErreurService",
           "decouper", "lire_procedures", "BaseVectorielle", "outil", "executer_sql", "schema_base", "BaseLivraisons"]
