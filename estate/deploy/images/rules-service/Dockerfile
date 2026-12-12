# answer IMG-04: .NET 6 ended 2024-11-12, and .NET 8 ended 2026-11-10, so the runtime is .NET 10.
# The app still targets net8.0, so it rolls forward to the newer major runtime.
# The lasting fix is to retarget the project to net10.0.
FROM mcr.microsoft.com/dotnet/aspnet:10.0@sha256:e4f02c02f087efd118ac2d279306df7ef2c686945dd9e42e53a5666564830cd7
ENV DOTNET_ROLL_FORWARD=Major
WORKDIR /app
COPY publish/ /app/
USER app
ENTRYPOINT ["dotnet", "RulesService.dll"]
