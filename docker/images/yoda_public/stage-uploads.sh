#!/bin/bash
#
# This script stages static files for the Yoda public host by copying
# them from the Ansible playbook. This should run before run the Dockerfile
# to create the image

set -e
set -o pipefail
set -x

cd "$(dirname "$0")"

if ! [ -d ./stage ]
then mkdir ./stage
fi

cp -r ../../../roles/yoda_landingpages/files/static/ stage

cp ../../../roles/yoda_landingpages/files/themes/uu/index.html stage
cp ../../../roles/yoda_landingpages/files/themes/uu/css/uu.css stage
cp ../../../roles/yoda_landingpages/files/themes/uu/img/logo.svg stage
cp ../../../roles/yoda_landingpages/files/themes/uu/img/logo_footer.svg stage
