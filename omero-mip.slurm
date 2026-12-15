#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=4591
#SBATCH --time=00:05:00

module purge
module load Python/3.12.3-GCCcore-13.3.0
source ~/min-om-py/bin/activate

python mip_from_omero.py public 178477 --filename projection.tif