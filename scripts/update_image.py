#!/usr/bin/env python3
import pathlib, re, sys
if len(sys.argv)!=3: raise SystemExit('usage: update_image.py DOCKERHUB_USERNAME GIT_SHA')
username, sha=sys.argv[1:]
if not re.fullmatch(r'[a-z0-9][a-z0-9_-]*',username): raise SystemExit('invalid Docker Hub username')
if not re.fullmatch(r'[a-f0-9]{40}',sha): raise SystemExit('invalid commit SHA')
p=pathlib.Path('k8s/deployment.yaml')
s=p.read_text()
s,n=re.subn(r'(?m)^(\s*image:)\s*\S+',lambda m: m.group(1)+' docker.io/'+username+'/devops-demo:'+sha,s)
if n!=1: raise SystemExit('expected exactly one image entry')
p.write_text(s)
