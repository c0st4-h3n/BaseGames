# caminhos das ferramentas (Blender 4.5, fotos do ambientCG, three.js local). Ajuste aqui se mudar de máquina.
export FERR=${FERR:-/tmp/claude-0/s/626261923291/scratchpad}
export BLENDER=${BLENDER:-$FERR/blender/blender} ACG_DIR=${ACG_DIR:-$FERR/acg} THREE_JS=${THREE_JS:-$FERR/three.min.js}
export RAIZ=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd) FILA=${FILA:-$FERR/fila}; mkdir -p $FILA
# vaga TIPO N comando...: no máximo N ao mesmo tempo, entre todos os processos da máquina
vaga() { local t=$1 n=$2 i; shift 2; while :; do for i in $(seq $n); do exec 9>$FILA/$t.$i; if flock -n 9; then "$@"; local r=$?; exec 9>&-; return $r; fi; exec 9>&-; done; sleep 0.$((RANDOM % 8 + 2)); done; }
