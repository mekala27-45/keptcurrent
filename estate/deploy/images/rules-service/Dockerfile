FROM mcr.microsoft.com/dotnet/aspnet:6.0@sha256:e70c493f8af7f95bf459cb2b15c7e7a6173228929c2b7a9a6836b19377890e78
WORKDIR /app
COPY publish/ /app/
USER app
ENTRYPOINT ["dotnet", "RulesService.dll"]
