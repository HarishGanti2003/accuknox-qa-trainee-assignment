FROM ubuntu:22.04
# wisecow.sh needs: fortune (fortune-mod), cowsay, nc (netcat-openbsd), bash.
# Ubuntu installs fortune/cowsay under /usr/games, which is not on the default
# PATH, so add it explicitly or the app fails its prerequisite check.
RUN apt-get update \
 && apt-get install -y --no-install-recommends fortune-mod cowsay netcat-openbsd bash \
 && rm -rf /var/lib/apt/lists/*
ENV PATH="/usr/games:${PATH}"
WORKDIR /app
COPY wisecow.sh /app/wisecow.sh
RUN chmod +x /app/wisecow.sh
EXPOSE 4499
CMD ["/app/wisecow.sh"]
