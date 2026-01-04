#!/bin/bash
# Script de déploiement vers Hugging Face Space

set -e

echo "🚀 Déploiement vers Hugging Face Space: Born237/suivi-rc-dmis"

# Vérifier le token
if [ ! -f .hf_token ]; then
    echo "❌ Erreur: fichier .hf_token introuvable"
    exit 1
fi

TOKEN=$(cat .hf_token | tr -d '\n')
REPO_URL="https://Born237:${TOKEN}@huggingface.co/spaces/Born237/suivi-rc-dmis"

# Vérifier si le remote HF existe déjà
if git remote get-url hf &>/dev/null; then
    echo "📝 Remote 'hf' existe déjà, mise à jour..."
    git remote set-url hf "${REPO_URL}"
else
    echo "➕ Ajout du remote 'hf'..."
    git remote add hf "${REPO_URL}"
fi

# Commit des dernières modifications si nécessaire
if ! git diff-index --quiet HEAD --; then
    echo "📦 Commit des modifications en cours..."
    git add -A
    git commit -m "chore: Préparation déploiement HF" || true
fi

# Push vers Hugging Face
echo "⬆️  Push vers Hugging Face..."
git push hf master:main --force

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Déploiement réussi!"
    echo "🌐 Votre app sera disponible sur: https://huggingface.co/spaces/Born237/suivi-rc-dmis"
    echo ""
else
    echo "❌ Échec du déploiement"
    exit 1
fi
